from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import create_app


def test_predict_returns_valid_probability_and_action_level():
    app = create_app()

    ingest_payload = {
        "telemetry": {
            "event_id": str(uuid4()),
            "track_id": "trk-100",
            "camera_id": "CAM-22",
            "zone_code": "WARD_A1",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "behavior": "LOITERING",
            "dwell_seconds": 480,
            "timestamp_utc": datetime.now(UTC).isoformat(),
        }
    }

    with TestClient(app) as client:
        ingest_response = client.post("/ingest", json=ingest_payload)
        assert ingest_response.status_code == 200

        predict_response = client.post(
            "/predict",
            json={"latitude": 28.6139, "longitude": 77.2090, "anpr_watchlist_match": True},
        )

    assert predict_response.status_code == 200
    body = predict_response.json()
    assert 0.0 <= body["base_probability"] <= 1.0
    assert 0.0 <= body["final_probability"] <= 1.0
    assert body["action_level"] in {"NORMAL", "WATCH", "ADVISORY", "ALERT", "CRITICAL"}
    assert len(body["feature_vector"]) == 16
