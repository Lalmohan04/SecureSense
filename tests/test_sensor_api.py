from fastapi.testclient import TestClient
from apps.api.main import app

client = TestClient(app)


def test_accepts_valid_simulation_event() -> None:
    response = client.post(
        "/api/v1/sensor/events",
        json={
            "device_id": "SENSOR_01",
            "temperature_c": 8.0,
            "humidity_percent": 42.0,
            "sequence": 105,
            "mode": "simulation",
        },
    )
    assert response.status_code == 202
    body = response.json()
    assert body["accepted"] is True
    assert "event_id" in body


def test_rejects_out_of_range_humidity() -> None:
    response = client.post(
        "/api/v1/sensor/events",
        json={
            "device_id": "SENSOR_01",
            "temperature_c": 8.0,
            "humidity_percent": 150,
            "sequence": 105,
            "mode": "simulation",
        },
    )
    assert response.status_code == 422
