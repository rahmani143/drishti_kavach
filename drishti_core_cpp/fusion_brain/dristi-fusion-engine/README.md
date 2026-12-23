# DRISTI Fusion Engine

Production-oriented reference implementation for the DRISTI Fusion Engine and predictive pipeline.

## What This Implements

- Asynchronous ingestion endpoint for high-frequency telemetry events.
- Strict zero-biometric ingestion contracts (rejects raw frames and biometric fields).
- Spatial hashing using Uber H3 at resolution 9.
- Rolling 15-minute feature aggregation by H3 cell.
- Calibrated XGBoost binary risk model with additive rule constraints.
- Action-level mapping from final probability score.
- Tier 2 ANPR and density connectors included as inert placeholders by default.
- Dockerized runtime with Mosquitto + FastAPI services.

## Project Layout

- app/main.py: FastAPI app and background worker lifecycle.
- app/api/routes.py: /ingest, /predict, /healthz endpoints.
- app/core/schemas.py: Pydantic schemas and strict payload validation.
- app/core/feature_store.py: Rolling window aggregation and ward risk enrichment.
- app/core/h3_indexer.py: H3 indexing utility.
- app/models/xgboost_model.py: Model training, calibration, and inference.
- app/models/rule_engine.py: Additive risk constraints and action mapping.
- app/data/census_wards.geojson: Ward-level risk multipliers.
- app/data/synthetic_train_SYNTHETIC.csv: Synthetic training seed dataset.
- mosquitto/mosquitto.conf: Local MQTT broker config.
- tests/: Ingestion and prediction validation tests.

## uv-Based Environment (All Processing Through uv)

1. Install uv (once):
   - PowerShell: `pip install uv`
2. Create and sync environment from pyproject:
   - `uv sync --all-groups`
3. Run tests through uv:
   - `uv run pytest -q`
4. Start API through uv:
   - `uv run uvicorn app.main:app --host 0.0.0.0 --port 8000`

All Python execution, including tests and server startup, is intended to run through `uv run`.

## API Examples

Health check:

- `GET /healthz`

Ingest telemetry:

- `POST /ingest`
- Body fields include event ID, track ID, camera ID, zone code, lat/lng, behavior, dwell seconds, UTC timestamp.

Predict risk:

- `POST /predict`
- Provide either `cell_id` or `latitude` + `longitude`.

## Docker

Build and run services:

- `docker compose up --build`

Services:

- Mosquitto on port 1883.
- Fusion Engine API on port 8000.

## Compliance Notes

- Initial training data and model generation are explicitly synthetic (`SYNTHETIC`).
- Tier 2 data channels are structurally present but dormant unless enabled.
- App container runs as non-root user (`dristiuser`).
