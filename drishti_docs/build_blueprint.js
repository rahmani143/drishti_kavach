const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  AlignmentType, BorderStyle, ShadingType, WidthType, HeadingLevel,
  PageBreak, convertInchesToTwip, NumberingLevel, LevelFormat,
  UnderlineType, PageOrientation,
} = require("docx");
const fs = require("fs");

// ── Page geometry ─────────────────────────────────────────────────────────────
const PW = 12240; // A4 width in DXA
const MARGIN = 1080; // 0.75 inch
const CONTENT_W = PW - MARGIN * 2;

// ── Palette (hex without #) ───────────────────────────────────────────────────
const NAVY   = "0A1F3D";
const BLUE   = "1B4F8A";
const BRIGHT = "2872D0";
const GOLD   = "C8920A";
const GREEN  = "1A6B3A";
const RED    = "B03030";
const AMBER  = "B86800";
const LIGHT  = "EBF2FF";
const LGRAY  = "F5F7FA";
const MGRAY  = "D8DFE8";
const TEXT   = "1C2B3A";
const MUTED  = "5A7080";
const WHITE  = "FFFFFF";

// ── Numbering (bullets) ───────────────────────────────────────────────────────
const BULLET_REF = 1;
const NUM_REF    = 2;
const numbering = {
  config: [
    {
      reference: "bullet-list",
      levels: [{
        level: 0, format: LevelFormat.BULLET, text: "•",
        alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 720, hanging: 360 } },
                 run: { font: "Calibri", size: 22 } },
      }],
    },
    {
      reference: "numbered-list",
      levels: [{
        level: 0, format: LevelFormat.DECIMAL, text: "%1.",
        alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 720, hanging: 360 } },
                 run: { font: "Calibri", size: 22 } },
      }],
    },
  ],
};

// ── Helpers ───────────────────────────────────────────────────────────────────
const t = (text, o = {}) =>
  new TextRun({ text, font: "Calibri", size: 22, color: TEXT, ...o });

const sp = (pts = 100) =>
  new Paragraph({ children: [new TextRun("")], spacing: { after: pts } });

const body = (text, after = 140) =>
  new Paragraph({
    children: [t(text)],
    spacing: { after },
    alignment: AlignmentType.LEFT,
  });

const bodyRuns = (runs, after = 140) =>
  new Paragraph({ children: runs, spacing: { after } });

const bullet = (text, bold_part = null) =>
  new Paragraph({
    children: bold_part
      ? [t(bold_part, { bold: true }), t(text)]
      : [t(text)],
    numbering: { reference: "bullet-list", level: 0 },
    spacing: { after: 80 },
  });

const numbered = (text) =>
  new Paragraph({
    children: [t(text)],
    numbering: { reference: "numbered-list", level: 0 },
    spacing: { after: 100 },
  });

const h1 = (text) =>
  new Paragraph({
    children: [t(text, { size: 30, bold: true, color: NAVY })],
    spacing: { before: 320, after: 80 },
    border: { bottom: { color: GOLD, size: 12, style: BorderStyle.SINGLE } },
  });

const h2 = (text) =>
  new Paragraph({
    children: [t(text, { size: 25, bold: true, color: BLUE })],
    spacing: { before: 260, after: 80 },
  });

const h3 = (text, color = TEXT) =>
  new Paragraph({
    children: [t(text, { size: 22, bold: true, color })],
    spacing: { before: 180, after: 60 },
  });

const label = (text, color = BRIGHT) =>
  new Paragraph({
    children: [t(text, { size: 18, bold: true, color, allCaps: true })],
    spacing: { after: 60 },
  });

const note = (text, color = MUTED) =>
  new Paragraph({
    children: [t(text, { size: 18, italics: true, color })],
    spacing: { after: 80 },
  });

const pageBreak = () =>
  new Paragraph({ children: [new PageBreak()], spacing: { after: 0 } });

// ── Shaded info box ───────────────────────────────────────────────────────────
const infoBox = (title, lines, bgColor = LGRAY, titleColor = NAVY) => {
  const rows = [];
  // Title row
  rows.push(new TableRow({
    children: [new TableCell({
      width: { size: CONTENT_W, type: WidthType.DXA },
      shading: { type: ShadingType.CLEAR, fill: NAVY, color: NAVY },
      margins: { top: 80, bottom: 80, left: 120, right: 120 },
      children: [new Paragraph({
        children: [t(title, { bold: true, color: WHITE, size: 22 })],
        spacing: { after: 0 },
      })],
    })],
  }));
  // Content row
  rows.push(new TableRow({
    children: [new TableCell({
      width: { size: CONTENT_W, type: WidthType.DXA },
      shading: { type: ShadingType.CLEAR, fill: bgColor, color: bgColor },
      margins: { top: 100, bottom: 100, left: 140, right: 140 },
      children: lines,
    })],
  }));
  return new Table({
    width: { size: CONTENT_W, type: WidthType.DXA },
    columnWidths: [CONTENT_W],
    rows,
    margins: { top: 0, bottom: 0, left: 0, right: 0 },
  });
};

// ── Status pill (inline) ──────────────────────────────────────────────────────
const statusRow = (status, text, color) =>
  new Paragraph({
    children: [
      t("  " + status + "  ", { bold: true, color: WHITE, highlight: null, size: 20,
        shading: { type: ShadingType.CLEAR, fill: color, color } }),
      t("  " + text, { size: 22, color: TEXT }),
    ],
    spacing: { after: 100 },
    indent: { left: 200 },
  });

// ── 2-col table ───────────────────────────────────────────────────────────────
const twoCol = (rows_data, hdr1, hdr2, w1, w2) => {
  const hdrStyle = { bold: true, color: WHITE, size: 21 };
  const rows = [
    new TableRow({
      tableHeader: true,
      children: [
        new TableCell({
          width: { size: w1, type: WidthType.DXA },
          shading: { type: ShadingType.CLEAR, fill: NAVY, color: NAVY },
          margins: { top: 80, bottom: 80, left: 120, right: 80 },
          children: [new Paragraph({ children: [t(hdr1, hdrStyle)], spacing: { after: 0 } })],
        }),
        new TableCell({
          width: { size: w2, type: WidthType.DXA },
          shading: { type: ShadingType.CLEAR, fill: NAVY, color: NAVY },
          margins: { top: 80, bottom: 80, left: 120, right: 80 },
          children: [new Paragraph({ children: [t(hdr2, hdrStyle)], spacing: { after: 0 } })],
        }),
      ],
    }),
    ...rows_data.map(([c1, c2], i) => new TableRow({
      children: [
        new TableCell({
          width: { size: w1, type: WidthType.DXA },
          shading: { type: ShadingType.CLEAR, fill: i % 2 === 0 ? WHITE : LGRAY, color: i % 2 === 0 ? WHITE : LGRAY },
          margins: { top: 80, bottom: 80, left: 120, right: 80 },
          children: [new Paragraph({ children: [t(c1, { size: 21 })], spacing: { after: 0 } })],
        }),
        new TableCell({
          width: { size: w2, type: WidthType.DXA },
          shading: { type: ShadingType.CLEAR, fill: i % 2 === 0 ? WHITE : LGRAY, color: i % 2 === 0 ? WHITE : LGRAY },
          margins: { top: 80, bottom: 80, left: 120, right: 80 },
          children: [new Paragraph({ children: [t(c2, { size: 21 })], spacing: { after: 0 } })],
        }),
      ],
    })),
  ];
  return new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: [w1, w2], rows });
};

// ── Code block ────────────────────────────────────────────────────────────────
const code = (lines) =>
  new Table({
    width: { size: CONTENT_W, type: WidthType.DXA },
    columnWidths: [CONTENT_W],
    rows: [new TableRow({
      children: [new TableCell({
        width: { size: CONTENT_W, type: WidthType.DXA },
        shading: { type: ShadingType.CLEAR, fill: "1E293B", color: "1E293B" },
        margins: { top: 120, bottom: 120, left: 200, right: 200 },
        children: lines.map(line => new Paragraph({
          children: [t(line, { font: "Courier New", size: 18, color: "90EE90" })],
          spacing: { after: 30 },
        })),
      })],
    })],
  });

// ── Checklist row ─────────────────────────────────────────────────────────────
const check = (text, done = true) =>
  new Paragraph({
    children: [
      t(done ? "☑ " : "☐ ", { bold: true, color: done ? GREEN : MUTED }),
      t(text),
    ],
    spacing: { after: 80 },
    indent: { left: 200 },
  });

// ═════════════════════════════════════════════════════════════════════════════
// DOCUMENT
// ═════════════════════════════════════════════════════════════════════════════
const doc = new Document({
  numbering,
  sections: [{
    properties: {
      page: { size: { width: PW, height: 15840 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } },
    },
    children: [

      // ══════════════════════════════════════════════════════════════════════
      // COVER
      // ══════════════════════════════════════════════════════════════════════
      new Paragraph({
        children: [t("DRISTI Technologies", { size: 36, bold: true, color: NAVY })],
        spacing: { after: 60 },
        alignment: AlignmentType.LEFT,
      }),
      new Paragraph({
        children: [t("Technology Build Blueprint", { size: 28, bold: true, color: BLUE })],
        spacing: { after: 60 },
      }),
      new Paragraph({
        children: [t("Step-by-step technical guide for Ibrahim — what to build, how to build it, and in what order", { size: 22, italics: true, color: MUTED })],
        spacing: { after: 40 },
        border: { bottom: { color: MGRAY, size: 6, style: BorderStyle.SINGLE } },
      }),
      sp(80),
      new Paragraph({
        children: [t("Version 1.0  ·  Internal Build Reference  ·  July 2026", { size: 20, color: MUTED })],
        spacing: { after: 400 },
      }),

      infoBox("WHAT THIS DOCUMENT IS", [
        body("This is the honest, legally-grounded technical blueprint for building DRISTI. It tells you exactly which data sources are real and buildable today, which ones require a government partner to activate, and which ones should never be mentioned again.", 100),
        body("Follow this order. Build what's in Tier 1 first. Pipe in Tier 2 when the pilot partner authorises it. Never write a line of code that touches Tier 4.", 0),
      ], LIGHT),

      sp(200),

      // ══════════════════════════════════════════════════════════════════════
      // SECTION 1 — ARCHITECTURE OVERVIEW
      // ══════════════════════════════════════════════════════════════════════
      pageBreak(),
      h1("01. Architecture Overview"),

      body("DRISTI is a three-layer system. Every component you build belongs to one of these layers. Understanding the layers first prevents you from building things in the wrong order or in the wrong place."),
      sp(80),

      infoBox("THE THREE LAYERS", [
        bodyRuns([t("EDGE LAYER  ", { bold: true, color: GOLD }), t("— runs on a ₹15K hardware node attached to 4 cameras. Does local inference only. Sends metadata, never raw video.")], 100),
        bodyRuns([t("FUSION ENGINE  ", { bold: true, color: GOLD }), t("— runs inside the government's own servers (TGICCC). Receives metadata from edge nodes + authorised data sources. Runs ML models. Outputs threat scores.")], 100),
        bodyRuns([t("COMMAND LAYER  ", { bold: true, color: GOLD }), t("— the dashboard and alert system police officers actually see. Receives fusion engine output only. Never touches raw data.")], 0),
      ], LIGHT),

      sp(120),
      body("The critical design principle is that no raw citizen data ever passes through a layer boundary. The edge node processes video locally and emits only structured metadata (person detected, loitering pattern, vehicle plate hash). The fusion engine receives only structured signals, never raw feeds."),
      sp(80),

      infoBox("DATA FLOW (simplified)", [
        body("Camera feed  →  Edge Node (local inference)  →  Metadata event stream", 60),
        body("Historical records  →  Ingestion connector  →  Normalised incident schema", 60),
        body("Public indicators  →  Data pipeline  →  Enrichment layer", 60),
        body("All three streams  →  Fusion Engine  →  Threat score + recommendation", 60),
        body("Threat score  →  Command dashboard  →  Officer instruction", 0),
      ], LGRAY),

      sp(200),

      // ══════════════════════════════════════════════════════════════════════
      // SECTION 2 — DATA SOURCES: WHAT'S REAL
      // ══════════════════════════════════════════════════════════════════════
      pageBreak(),
      h1("02. Data Sources — What Is Real, What Is Not"),

      body("Out of the 9 sources in the original pitch, only 3 are legally accessible to a private company today. The rest require either a government partner or should never be mentioned. This section is the foundation of everything else — get this wrong and the whole build is on sand."),
      sp(100),

      // ── TIER 1 ──
      h2("Tier 1 — Build Now (Accessible Today, No Partner Needed)"),

      h3("Source 1: CCTV / Video Feed", GREEN),
      label("STATUS: BUILD IMMEDIATELY", GREEN),
      body("This is the core sensor. If you have camera access you can build this today. All processing happens locally on the edge node — nothing is streamed to a central server."),
      bullet("Input: Raw RTSP camera stream (H.264 or H.265)"),
      bullet("Processing: Local inference on edge node only"),
      bullet("Output: Structured JSON event (person_detected, vehicle_detected, behaviour_class, timestamp, camera_id)"),
      bullet("Accuracy targets: Face recognition 88%, vehicle detection 92%"),
      note("Never stream raw video off the edge node. Only structured events leave the device."),
      sp(100),

      h3("Source 2: Temporal and Seasonal Patterns", GREEN),
      label("STATUS: BUILD IMMEDIATELY", GREEN),
      body("This source requires zero permissions. It is derived entirely from calendar data, historical weather, time-of-day, and publicly documented seasonal crime patterns. This alone meaningfully improves prediction."),
      bullet("Inputs: Day of week, time of day, public holiday calendar, weather API (OpenWeatherMap or IMD), local festival / event calendar"),
      bullet("Data: NCRB published crime statistics by month/season (public PDF reports — scrape or manually encode)"),
      bullet("Output: Temporal risk multiplier (float 0.0–2.0) per time window"),
      note("Source: NCRB Annual Crime in India reports — freely downloadable at ncrb.gov.in"),
      sp(100),

      h3("Source 3: Socioeconomic Indicators", GREEN),
      label("STATUS: BUILD IMMEDIATELY", GREEN),
      body("All of this is public data. Census of India, municipal corporation open data portals, and NCRB ward-level crime aggregates give you meaningful geographic risk signals."),
      bullet("Inputs: Census 2011/2021 ward-level data (literacy rate, unemployment proxy, population density)"),
      bullet("Inputs: GHMC zone data (Hyderabad municipal open data)"),
      bullet("Inputs: NCRB district-level aggregates"),
      bullet("Output: Geographic risk layer (GeoJSON with risk score per polygon)"),
      note("All census data: censusindia.gov.in — free download. GHMC open data: ghmc.gov.in/opendata"),
      sp(120),

      // ── TIER 2 ──
      h2("Tier 2 — Build the Pipeline Now, Data Arrives With the Partner"),

      body("These sources are real and valuable. The engineering work is yours to do now. The data itself only arrives when a police department formally authorises sharing under their own legal authority — which is exactly what the pilot proposal sets up."),
      sp(80),

      h3("Source 4: Historical Incident Records", AMBER),
      label("STATUS: BUILD PIPELINE — DATA COMES FROM PARTNER", AMBER),
      body("The police department holds this data. DRISTI does not access it — the department shares it with you under their own authority for the pilot. Your job now is to build the ingestion schema so when the data arrives, it slots straight in."),
      bullet("Build: Normalised incident schema (incident_id, crime_type, lat/lon, timestamp, resolved: bool)"),
      bullet("Build: Ingestion script that accepts CSV or database dump and normalises to your schema"),
      bullet("Build: Validation layer (checks for completeness, flags anomalies before ingestion)"),
      bullet("Keep inert: The pipeline sits empty until authorised data arrives — do not populate with scraped or estimated data"),
      note("In demos, use clearly labelled synthetic data only. Never let synthetic output be mistaken for real."),
      sp(100),

      h3("Source 5: Aggregate Mobility / Density Signal", AMBER),
      label("STATUS: BUILD PIPELINE — SOURCE VIA LICENSED VENDOR", AMBER),
      body("This is aggregate, anonymised crowd density data — not individual tracking. The sourcing path is a commercial agreement with a licensed telecom analytics vendor (companies like Jio, Airtel Analytics, or a third-party aggregator sell this legally)."),
      bullet("Build: Ingestion connector for aggregate density grid (expected format: CSV/JSON with grid_id, timestamp, density_score)"),
      bullet("Build: Normalisation to your geographic polygon layer"),
      bullet("Do NOT build: Any system that ingests or stores individual device identifiers"),
      bullet("Do NOT say: 'We track cell tower data.' Say: 'We use licensed aggregate mobility signals.'"),
      note("This is a legal and commercial task, not an engineering one. Build the pipe. Srinadh closes the vendor deal."),
      sp(100),

      h3("Source 6: ANPR Data (Automatic Number Plate Recognition)", AMBER),
      label("STATUS: BUILD INTEGRATION — ACTIVATES WITH DEPARTMENT ACCESS", AMBER),
      body("The police already have ANPR cameras and a database. DRISTI does not operate its own ANPR — it integrates with the department's existing system when they authorise it."),
      bullet("Build: API connector that accepts plate-match events from the department's ANPR system"),
      bullet("Build: Vehicle watchlist lookup (against department-provided list, not your own)"),
      bullet("Build: Output normalised plate-event schema (plate_hash, location_id, timestamp, watchlist_match: bool)"),
      bullet("Keep inert: No live plate data until the department connects their system"),
      sp(120),

      // ── TIER 3 ──
      h2("Tier 3 — De-prioritise (Low Value, High Risk)"),

      h3("Source 7: Social Sentiment", RED),
      label("DO NOT BUILD NOW — LOW PRIORITY", RED),
      body("Social media signals add minimal accuracy uplift for hyperlocal crime prediction. The legal compliance overhead (platform ToS, Indian IT Act) is not worth it at this stage."),
      bullet("If ever pursued: Use only licensed public APIs (Twitter/X Academic API, not scraping)"),
      bullet("Action now: Ignore this entirely. Build the core first."),
      sp(100),

      h3("Source 8: Geopolitical Threat Feeds", RED),
      label("REMOVE FROM ALL PITCHES", RED),
      body("This has no defensible relevance to hyperlocal crime prediction in Hyderabad. It makes the pitch sound overreaching and raises questions you cannot answer. Remove it."),
      sp(120),

      // ── TIER 4 ──
      h2("Tier 4 — Drop Entirely (Never Mention Again)"),

      infoBox("STOP. NEVER BUILD. NEVER MENTION.", [
        bodyRuns([t("NATGRID Telemetry Registries  ", { bold: true, color: "FF6B6B" }), t("— Restricted national intelligence infrastructure. No private company has or should claim a path to this.", { color: WHITE })], 80),
        bodyRuns([t("Individual Cell-Tower Metadata  ", { bold: true, color: "FF6B6B" }), t("— Surveillance-grade data requiring law-enforcement legal authority. Not something DRISTI pursues.", { color: WHITE })], 80),
        bodyRuns([t("Financial Transaction Ledgers  ", { bold: true, color: "FF6B6B" }), t("— Financial surveillance data. No legitimate access path for this use case.", { color: WHITE })], 80),
        bodyRuns([t("Prison Inmate Registries  ", { bold: true, color: "FF6B6B" }), t("— Restricted. No clear lawful purpose for this product.", { color: WHITE })], 0),
      ], "1E293B"),

      sp(200),

      // ══════════════════════════════════════════════════════════════════════
      // SECTION 3 — EDGE NODE: FULL BUILD SPEC
      // ══════════════════════════════════════════════════════════════════════
      pageBreak(),
      h1("03. Edge Node — Full Build Specification"),

      body("The edge node is the physical hardware that attaches to 4 cameras and runs all local inference. This is the first thing to get working. Everything else depends on having a reliable, structured event stream coming off this device."),
      sp(80),

      h2("3.1 Hardware"),
      twoCol([
        ["Raspberry Pi 5 (8GB RAM)", "₹5,500 — runs all inference workloads"],
        ["Hailo-8 NPU accelerator",  "₹3,000 — offloads neural network inference from CPU"],
        ["4-camera connection kit",  "₹2,000 — MIPI or USB-C camera interfaces"],
        ["Enclosure + heatsinks",    "₹1,500 — outdoor-rated, passive cooling"],
        ["Setup + firmware",         "₹2,000 — installation and provisioning"],
        ["Total per node",           "₹12,000 (sold at ₹15,000 — 20% margin)"],
      ], "Component", "Detail / Cost", 5000, 7000),
      sp(120),

      h2("3.2 Software Stack — Edge Node"),
      twoCol([
        ["OS",              "Raspberry Pi OS Lite (64-bit, headless)"],
        ["Runtime",         "Python 3.11 + asyncio event loop"],
        ["Video capture",   "OpenCV 4.8 (RTSP stream ingestion)"],
        ["Face detection",  "YOLOv8n-face — lightweight, Hailo-optimised"],
        ["Vehicle detect",  "YOLOv8s — Hailo INT8 quantised model"],
        ["Behaviour model", "Custom LSTM on top of pose keypoints (MediaPipe)"],
        ["Event output",    "MQTT broker → central fusion engine"],
        ["Config mgmt",     "YAML config per node (camera_ids, thresholds, zone_id)"],
      ], "Component", "Technology", 3500, 8500),
      sp(120),

      h2("3.3 Models to Build (in order)"),

      h3("Step 1 — Person and Vehicle Detection"),
      body("Use pretrained YOLOv8n (nano) for people, YOLOv8s (small) for vehicles. Quantise both to INT8 for Hailo-8. Do not train from scratch — fine-tune on Indian street footage if available."),
      numbered("Download YOLOv8n from ultralytics.com"),
      numbered("Run hailo_model_zoo conversion script to generate HEF (Hailo Executable Format)"),
      numbered("Load HEF via hailo_platform Python SDK on the Pi"),
      numbered("Test: achieve 30+ FPS on 1080p input"),
      sp(100),

      h3("Step 2 — Behaviour Classification"),
      body("This is the most important model. It classifies whether a detected person is loitering, circling, acting normally, or fleeing. Build this as a sequence model over bounding-box tracks."),
      numbered("Track each detected person across frames using DeepSORT (simple, well-documented)"),
      numbered("Extract features per track: speed, direction changes, dwell time, distance from camera centre"),
      numbered("Build a simple LSTM (2 layers, hidden size 64) that takes 30-frame sequences and outputs class probabilities"),
      numbered("Classes: NORMAL, LOITERING, CIRCLING, FLEEING — start with synthetic tracks, validate on real footage"),
      numbered("Target: 80%+ accuracy on LOITERING vs NORMAL before moving on"),
      sp(100),

      h3("Step 3 — Event Emission"),
      body("Every detection that crosses a confidence threshold becomes a structured JSON event sent via MQTT to the central fusion engine."),
      sp(60),
      code([
        '{',
        '  "event_id": "uuid-v4",',
        '  "camera_id": "hyd_atm_042",',
        '  "zone_id": "cyberabad_west",',
        '  "timestamp": "2026-07-15T02:17:43Z",',
        '  "event_type": "LOITERING_DETECTED",',
        '  "confidence": 0.84,',
        '  "person_track_id": "track_0091",',
        '  "vehicle_plate_hash": null,',
        '  "duration_seconds": 187',
        '}',
      ]),
      sp(60),
      note("Never include face images, raw video frames, or biometric data in the event payload."),
      sp(200),

      // ══════════════════════════════════════════════════════════════════════
      // SECTION 4 — FUSION ENGINE
      // ══════════════════════════════════════════════════════════════════════
      pageBreak(),
      h1("04. Fusion Engine — Step-by-Step Build"),

      body("The fusion engine is the brain of DRISTI. It runs on the government's servers (or your cloud during development). It receives events from edge nodes, enriches them with contextual data, runs the threat model, and outputs a threat score + recommended action."),
      sp(80),

      h2("4.1 Stack"),
      twoCol([
        ["Language",      "Python 3.11"],
        ["API framework", "FastAPI (async, fast, well-documented)"],
        ["Database",      "PostgreSQL 15 + PostGIS extension (geospatial queries)"],
        ["Message queue", "MQTT (Mosquitto broker) — receives edge events"],
        ["ML framework",  "PyTorch 2.0 (fusion model) + scikit-learn (feature engineering)"],
        ["Cache",         "Redis 7 — stores recent event windows per zone"],
        ["Containerised", "Docker + Docker Compose (easy to deploy on gov servers)"],
        ["Auth",          "JWT tokens — every request authenticated"],
      ], "Component", "Technology", 3500, 8500),
      sp(120),

      h2("4.2 The Fusion Model — How It Works"),

      body("The fusion model is not magic. It is a structured combination of a rule engine (for hard constraints) and a gradient boosted classifier (for probabilistic scoring). Build the rule engine first, add the ML layer second."),
      sp(80),

      h3("Step 1 — Feature Engineering"),
      body("Every incoming event gets enriched with contextual features before the model sees it. This enrichment step is what makes fusion powerful."),
      bullet("Temporal features: hour_of_day, day_of_week, is_holiday, days_since_last_incident_in_zone"),
      bullet("Spatial features: zone_crime_rate_30d, zone_crime_rate_7d, nearest_police_station_distance_km"),
      bullet("Socioeconomic features: zone_risk_score (from census + NCRB data)"),
      bullet("Event features: behaviour_class, confidence, track_duration_seconds"),
      bullet("Weather features: is_night, precipitation_mm, visibility_km"),
      sp(80),

      h3("Step 2 — Rule Engine (Build This First)"),
      body("Hard rules that trigger regardless of ML score. These handle obvious high-confidence cases and give you something to demo while the ML model is being trained."),
      sp(60),
      code([
        "RULE: KNOWN_OFFENDER_ALERT",
        "  IF face_match_confidence > 0.85",
        "  AND person_in_watchlist == True",
        "  THEN threat_score = 0.95, action = DISPATCH_IMMEDIATELY",
        "",
        "RULE: LOITERING_HIGH_RISK_ZONE",
        "  IF behaviour_class == LOITERING",
        "  AND zone_crime_rate_7d > threshold_high",
        "  AND time_of_day IN [22:00, 04:00]",
        "  THEN threat_score += 0.30",
        "",
        "RULE: CIRCLING_PATTERN",
        "  IF same_track_id seen at 3+ locations within 20 min",
        "  THEN threat_score += 0.25, flag = CIRCLING_PATTERN",
      ]),
      sp(80),

      h3("Step 3 — ML Threat Classifier (Build Second)"),
      body("A gradient boosted classifier (XGBoost or LightGBM) trained on synthetic data initially, then retrained on real incident data once the pilot provides it."),
      numbered("Feature vector: 15–20 features per event window (from Step 1 above)"),
      numbered("Target variable: crime_occurred_within_60min (binary, derived from historical records)"),
      numbered("Model: XGBoost classifier, 200 estimators, max_depth=6 — start simple"),
      numbered("Output: probability score 0.0–1.0"),
      numbered("Combine with rule engine: final_score = max(rule_score, ml_score)"),
      note("Train on synthetic data first. Label it clearly. When pilot data arrives, retrain immediately — that is the moment of truth."),
      sp(80),

      h3("Step 4 — Action Mapping"),
      twoCol([
        ["0.0 – 0.40", "NORMAL — log event, no action"],
        ["0.40 – 0.60", "WATCH — flag in dashboard, no dispatch"],
        ["0.60 – 0.75", "ADVISORY — suggest patrol check"],
        ["0.75 – 0.90", "ALERT — recommend dispatch, send push notification"],
        ["0.90 – 1.00", "CRITICAL — dispatch immediately, escalate to supervisor"],
      ], "Threat Score Range", "Action", 3000, 9000),
      sp(200),

      // ══════════════════════════════════════════════════════════════════════
      // SECTION 5 — COMMAND DASHBOARD
      // ══════════════════════════════════════════════════════════════════════
      pageBreak(),
      h1("05. Command Dashboard — Build Specification"),

      body("The dashboard is what police officers actually see. It must be simple enough that a constable can act on it in under 30 seconds. Every design decision should be tested against that standard."),
      sp(80),

      h2("5.1 Stack"),
      twoCol([
        ["Frontend",    "React 18 + TypeScript"],
        ["Map library", "Mapbox GL JS or Leaflet (Leaflet is free, simpler)"],
        ["Charts",      "Recharts (simple, well-documented)"],
        ["Real-time",   "WebSocket connection to fusion engine (Socket.IO)"],
        ["Auth",        "JWT — role-based (admin, supervisor, field officer)"],
        ["Mobile",      "React Native (field officer app — build this after web version)"],
      ], "Component", "Technology", 3500, 8500),
      sp(120),

      h2("5.2 Screens to Build (in order)"),

      h3("Screen 1 — Live Threat Map"),
      body("A map of the city with colour-coded threat zones. Each zone updates in real time as events come in. Clicking a zone shows the events driving the threat score."),
      bullet("Green zones: score < 0.40 — normal"),
      bullet("Amber zones: score 0.40–0.74 — watch / advisory"),
      bullet("Red zones: score 0.75+ — alert, requires response"),
      bullet("Clicking a zone: shows top 3 contributing events, threat score breakdown, recommended action"),
      note("No raw camera feeds on this screen. Only structured threat data."),
      sp(80),

      h3("Screen 2 — Patrol Instructions"),
      body("This is the single most important screen. It shows each officer on duty their instruction for the next shift window. One sentence. Actionable."),
      bullet('"Patrol Sector 14B, Jubilee Hills between 02:00–03:30. LOITERING pattern detected, 76% confidence."'),
      bullet("Officer sees: their name, their beat, the instruction, the threat score, a map pin"),
      bullet("Officer action: Acknowledge (marks as received), Complete (marks as done), Escalate"),
      sp(80),

      h3("Screen 3 — Analytics Dashboard"),
      body("Historical view for supervisors. Shows prediction accuracy, false positive rate, crimes prevented (inferred), patrol coverage vs. threat zones over time."),
      sp(120),

      h2("5.3 Mobile App (Field Officer)"),
      body("Build this after the web version is stable. The mobile app is a simplified version of Screen 2 — the officer sees their instruction, a map, and three buttons: Acknowledge, On Scene, Complete."),
      bullet("Push notifications: Officer receives alert when a new instruction is assigned"),
      bullet("GPS tracking (optional, with officer consent): Allows supervisor to confirm patrol coverage"),
      bullet("Offline capable: Instructions cached locally in case of network loss"),
      sp(200),

      // ══════════════════════════════════════════════════════════════════════
      // SECTION 6 — BUILD ORDER (WEEK BY WEEK)
      // ══════════════════════════════════════════════════════════════════════
      pageBreak(),
      h1("06. Build Order — Week by Week"),

      body("This is the sequence. Do not skip ahead. Each week builds directly on the previous one."),
      sp(80),

      infoBox("WEEKS 1–2: Get One Camera Working End-to-End", [
        check("Set up Raspberry Pi 5 with Hailo-8"),
        check("Install YOLOv8n, run person detection on live camera feed"),
        check("Implement DeepSORT tracking — assign track IDs across frames"),
        check("Emit first structured JSON event to local MQTT broker"),
        check("Goal: Camera feeds in → structured event stream out. Nothing else."),
      ], LIGHT),
      sp(80),

      infoBox("WEEKS 3–4: Behaviour Classification", [
        check("Collect 2–4 hours of camera footage (real or staged)", false),
        check("Label clips: NORMAL, LOITERING, CIRCLING, FLEEING", false),
        check("Build and train LSTM behaviour classifier on labelled clips", false),
        check("Target: 80%+ accuracy on held-out validation set", false),
        check("Emit behaviour_class in the event payload", false),
        check("Goal: Events now carry a behaviour classification, not just detection.", false),
      ], LIGHT),
      sp(80),

      infoBox("WEEKS 5–6: Build Fusion Engine Core", [
        check("Set up PostgreSQL + PostGIS, define event schema", false),
        check("Set up Redis — event window cache per zone", false),
        check("Implement temporal feature engineering (time, weather, calendar)", false),
        check("Load NCRB + census data, build geographic risk layer (GeoJSON)", false),
        check("Implement rule engine (3–5 hard rules first)", false),
        check("Goal: Events in → threat score out. Rule-based only at this stage.", false),
      ], LIGHT),
      sp(80),

      infoBox("WEEKS 7–8: ML Layer + Synthetic Validation", [
        check("Generate synthetic incident dataset (2,000+ records, clearly labelled SYNTHETIC)", false),
        check("Train XGBoost classifier on synthetic data", false),
        check("Combine ML score with rule engine — take max()", false),
        check("Build FastAPI endpoint: POST /event → returns threat_score, action, contributing_factors", false),
        check("Goal: End-to-end pipeline from camera event to threat score.", false),
      ], LIGHT),
      sp(80),

      infoBox("WEEKS 9–10: Command Dashboard v1", [
        check("Build React app with Leaflet map", false),
        check("Connect to fusion engine via WebSocket — live zone colour updates", false),
        check("Build Patrol Instructions screen — one instruction per officer", false),
        check("Build basic auth (admin / supervisor roles)", false),
        check("Goal: A police supervisor can open a browser and see live threat zones.", false),
      ], LIGHT),
      sp(80),

      infoBox("WEEKS 11–12: Pilot Preparation", [
        check("Build historical incident data ingestion pipeline (Schema ready, data inert)", false),
        check("Conduct internal demo — Srinadh walks through full end-to-end flow", false),
        check("Document everything: data flow diagrams, API specs, privacy architecture", false),
        check("Prepare pilot dataset (synthetic, clearly labelled) for Commissioner meeting", false),
        check("Goal: Ready to demo to TGICCC. Honest about what is synthetic.", false),
      ], LIGHT),

      sp(200),

      // ══════════════════════════════════════════════════════════════════════
      // SECTION 7 — WHAT TO SAY AND NOT SAY
      // ══════════════════════════════════════════════════════════════════════
      pageBreak(),
      h1("07. How to Talk About the System — Exact Language"),

      body("This section exists because the wrong words in one meeting can end the company. These are the approved framings — use them every time."),
      sp(80),

      infoBox("NEVER SAY THIS", [
        body('"We fuse 9 data sources including telecom and financial data."', 80),
        body('"Our system is validated at 82% accuracy."', 80),
        body('"We access NATGRID / cell tower data / prison records."', 0),
      ], "FFF0F0"),
      sp(100),

      infoBox("SAY THIS INSTEAD", [
        body('"We fuse CCTV with the operational data a department authorises us to use — historical incident patterns, temporal signals, and public indicators — designed to scale as more authorised sources come online."', 100),
        body('"We have validated the fusion architecture end-to-end on synthetic data. The pilot is where we validate it on real department data for the first time."', 100),
        body('"We do not access restricted data sources. We build the pipelines. The department controls what flows through them."', 0),
      ], LIGHT),

      sp(200),

      // ══════════════════════════════════════════════════════════════════════
      // SECTION 8 — COMMIT CHECKLIST
      // ══════════════════════════════════════════════════════════════════════
      pageBreak(),
      h1("08. Pre-Commit Checklist"),

      body("Run through this before every commit to the repo. If any item is unchecked, fix it before committing. A due-diligence reviewer will read the code — it needs to match what you say in meetings."),
      sp(80),

      infoBox("IBRAHIM'S COMMIT CHECKLIST", [
        check("Tier 1 sources only use real, public data (NCRB, census, camera feed)", false),
        check("Tier 2 pipelines are built but contain no live data (inert connectors only)", false),
        check("Every synthetic dataset is labelled SYNTHETIC in the filename and in the output", false),
        check("Zero references to NATGRID, financial ledgers, prison registries anywhere in codebase", false),
        check("No code comments that mention data sources you do not have access to", false),
        check("Every API endpoint requires authentication", false),
        check("No raw video or biometric data stored anywhere — only structured events", false),
        check("Pitch deck language matches the 'Say Instead' framing above", false),
      ], LIGHT),

      sp(200),

      // ══════════════════════════════════════════════════════════════════════
      // SECTION 9 — TECH STACK SUMMARY
      // ══════════════════════════════════════════════════════════════════════
      pageBreak(),
      h1("09. Full Tech Stack — Quick Reference"),

      sp(60),
      twoCol([
        ["Edge OS",           "Raspberry Pi OS Lite 64-bit"],
        ["Edge runtime",      "Python 3.11, asyncio"],
        ["Video capture",     "OpenCV 4.8"],
        ["Detection models",  "YOLOv8n (face), YOLOv8s (vehicle) — Hailo INT8"],
        ["Tracking",          "DeepSORT"],
        ["Behaviour model",   "LSTM (PyTorch 2.0)"],
        ["Event transport",   "MQTT (Mosquitto)"],
        ["Fusion DB",         "PostgreSQL 15 + PostGIS"],
        ["Fusion cache",      "Redis 7"],
        ["Fusion API",        "FastAPI + Uvicorn"],
        ["Fusion ML",         "XGBoost + scikit-learn"],
        ["Feature store",     "PostgreSQL (materialised views)"],
        ["Dashboard frontend","React 18 + TypeScript + Leaflet"],
        ["Real-time comms",   "Socket.IO (WebSocket)"],
        ["Auth",              "JWT (RS256)"],
        ["Mobile (later)",    "React Native"],
        ["Containers",        "Docker + Docker Compose"],
        ["Monitoring",        "Prometheus + Grafana (optional, add later)"],
        ["Dev environment",   "VS Code + Docker Desktop"],
        ["Version control",   "Git + GitHub (private repo)"],
      ], "Layer / Component", "Technology", 4500, 7500),

      sp(200),

      // ── Final note ────────────────────────────────────────────────────────
      h1("Final Principle"),
      new Paragraph({
        children: [t("Build what is legally and ethically accessible. Architect for the rest. Pitch the truth.", { size: 26, bold: true, color: NAVY, italics: true })],
        spacing: { after: 160 },
        alignment: AlignmentType.CENTER,
      }),
      body("That is the version that survives a technical review, a due-diligence process, and an honest question from a police commissioner.", 0),
      new Paragraph({
        children: [t("That is the version that earns the trust this product needs to succeed.", { italics: true, color: MUTED })],
        spacing: { after: 0 },
        alignment: AlignmentType.CENTER,
      }),

    ],
  }],
});

// Packer.toBuffer(doc).then(buf => {
//   fs.writeFileSync("/home/claude/DRISTI_Build_Blueprint.docx", buf);
//   console.log("Done");
// });


Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync("DRISTI_Build_Blueprint.docx", buf);
  console.log("Done! File saved as DRISTI_Build_Blueprint.docx");
});
