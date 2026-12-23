from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path

import numpy as np

from app.core.h3_indexer import lat_lng_to_cell
from app.core.schemas import BehaviorCategory, EdgeTelemetryEvent


@dataclass(slots=True)
class EventSnapshot:
    timestamp_utc: datetime
    behavior: BehaviorCategory
    dwell_seconds: int
    track_id: str
    zone_code: str


class WardRiskStore:
    def __init__(self, geojson_path: Path):
        self._risk_by_zone: dict[str, tuple[float, float]] = {}
        self._load_geojson(geojson_path)

    def _load_geojson(self, geojson_path: Path) -> None:
        if not geojson_path.exists():
            return
        raw = json.loads(geojson_path.read_text(encoding="utf-8"))
        for feature in raw.get("features", []):
            props = feature.get("properties", {})
            ward_code = props.get("ward_code")
            risk_score = float(props.get("census_risk_score", 0.5))
            ncrb_multiplier = float(props.get("ncrb_multiplier", 0.5))
            if ward_code:
                self._risk_by_zone[ward_code] = (risk_score, ncrb_multiplier)

    def get_scores(self, zone_code: str) -> tuple[float, float]:
        return self._risk_by_zone.get(zone_code, (0.5, 0.5))


class RollingFeatureStore:
    def __init__(self, window_minutes: int, h3_resolution: int, ward_risk_store: WardRiskStore):
        self.window = timedelta(minutes=window_minutes)
        self.h3_resolution = h3_resolution
        self.ward_risk_store = ward_risk_store
        self._events: dict[str, deque[EventSnapshot]] = defaultdict(deque)

    def ingest_event(self, event: EdgeTelemetryEvent) -> str:
        cell_id = lat_lng_to_cell(event.latitude, event.longitude, self.h3_resolution)
        self._events[cell_id].append(
            EventSnapshot(
                timestamp_utc=event.timestamp_utc.astimezone(UTC),
                behavior=event.behavior,
                dwell_seconds=event.dwell_seconds,
                track_id=event.track_id,
                zone_code=event.zone_code,
            )
        )
        self._prune(cell_id, now=event.timestamp_utc.astimezone(UTC))
        return cell_id

    def _prune(self, cell_id: str, now: datetime) -> None:
        events = self._events[cell_id]
        cutoff = now - self.window
        while events and events[0].timestamp_utc < cutoff:
            events.popleft()

    def build_feature_vector(self, cell_id: str, now: datetime | None = None) -> np.ndarray:
        now = (now or datetime.now(UTC)).astimezone(UTC)
        if cell_id not in self._events:
            return self._default_vector(now)

        self._prune(cell_id, now)
        events = list(self._events[cell_id])
        if not events:
            return self._default_vector(now)

        total_event_count = len(events)
        loitering_count = sum(1 for e in events if e.behavior == BehaviorCategory.LOITERING)
        circling_count = sum(1 for e in events if e.behavior == BehaviorCategory.CIRCLING)
        fleeing_count = sum(1 for e in events if e.behavior == BehaviorCategory.FLEEING)

        dwell_values = [e.dwell_seconds for e in events]
        max_dwell_time = float(max(dwell_values))
        avg_dwell_time = float(sum(dwell_values) / len(dwell_values))
        unique_track_count = float(len({e.track_id for e in events}))

        hour = now.hour
        day = now.weekday()
        weekend_flag = 1.0 if day >= 5 else 0.0
        nighttime_flag = 1.0 if hour >= 22 or hour <= 4 else 0.0

        hour_angle = (2.0 * np.pi * hour) / 24.0
        dow_angle = (2.0 * np.pi * day) / 7.0

        latest_zone_code = events[-1].zone_code
        ward_risk, ncrb_multiplier = self.ward_risk_store.get_scores(latest_zone_code)

        loitering_night_interaction = float(loitering_count) * nighttime_flag

        vector = np.array(
            [
                float(total_event_count),
                float(loitering_count),
                float(circling_count),
                float(fleeing_count),
                max_dwell_time,
                avg_dwell_time,
                unique_track_count,
                float(np.sin(hour_angle)),
                float(np.cos(hour_angle)),
                float(np.sin(dow_angle)),
                float(np.cos(dow_angle)),
                weekend_flag,
                nighttime_flag,
                float(ward_risk),
                float(ncrb_multiplier),
                loitering_night_interaction,
            ],
            dtype=float,
        )
        return vector

    def _default_vector(self, now: datetime) -> np.ndarray:
        hour = now.hour
        day = now.weekday()
        weekend_flag = 1.0 if day >= 5 else 0.0
        nighttime_flag = 1.0 if hour >= 22 or hour <= 4 else 0.0
        hour_angle = (2.0 * np.pi * hour) / 24.0
        dow_angle = (2.0 * np.pi * day) / 7.0
        return np.array(
            [
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                float(np.sin(hour_angle)),
                float(np.cos(hour_angle)),
                float(np.sin(dow_angle)),
                float(np.cos(dow_angle)),
                weekend_flag,
                nighttime_flag,
                0.5,
                0.5,
                0.0,
            ],
            dtype=float,
        )
