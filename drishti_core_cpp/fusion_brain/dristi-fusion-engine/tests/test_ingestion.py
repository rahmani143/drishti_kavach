from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import create_app


def test_ingest_rejects_raw_frame_payload():
    app = create_app()
    payload = {
        "telemetry": {
            "event_id": str(uuid4()),
            "track_id": "trk-1",
            "camera_id": "CAM-17",
            "zone_code": "WARD_A1",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "behavior": "LOITERING",
            "dwell_seconds": 120,
            "timestamp_utc": datetime.now(UTC).isoformat(),
            "raw_frame": "base64-would-go-here"
        }
    }

    with TestClient(app) as client:
        response = client.post("/ingest", json=payload)

    assert response.status_code == 422


def test_ingest_accepts_structured_payload():
    app = create_app()
    payload = {
        "telemetry": {
            "event_id": str(uuid4()),
            "track_id": "trk-2",
            "camera_id": "CAM-18",
            "zone_code": "WARD_B2",
            "latitude": 28.6140,
            "longitude": 77.2100,
            "behavior": "NORMAL",
            "dwell_seconds": 34,
            "timestamp_utc": datetime.now(UTC).isoformat(),
        },
        "data_origin": "ACTIVE"
    }

    with TestClient(app) as client:
        response = client.post("/ingest", json=payload)

    assert response.status_code == 200
    assert response.json()["status"] == "accepted"
