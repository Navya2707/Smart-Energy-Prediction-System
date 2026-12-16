from fastapi.testclient import TestClient
from src.api import app

client = TestClient(app)

VALID_HISTORY = [50000 + (i * 2) for i in range(169)]

VALID_PAYLOAD = {
    "last_timestamp": "2020-09-30T23:00:00+00:00",
    "demand_history": VALID_HISTORY
}


def test_health_check():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "active"


def test_valid_prediction():
    response = client.post("/predict", json=VALID_PAYLOAD)

    assert response.status_code == 200

    data = response.json()

    assert data["country"] == "Germany"
    assert data["prediction_horizon"] == "Next 1 hour"
    assert "predicted_demand_mw" in data
    assert "uncertainty_interval" in data
    assert "lower_bound_mw" in data["uncertainty_interval"]
    assert "upper_bound_mw" in data["uncertainty_interval"]


def test_prediction_with_insufficient_history():
    payload = VALID_PAYLOAD.copy()
    payload["demand_history"] = [50000] * 100

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


def test_prediction_with_zero_demand():
    payload = VALID_PAYLOAD.copy()
    payload["demand_history"] = [50000] * 168 + [0]

    response = client.post("/predict", json=payload)

    assert response.status_code == 400


def test_prediction_with_negative_demand():
    payload = VALID_PAYLOAD.copy()
    payload["demand_history"] = [50000] * 168 + [-100]

    response = client.post("/predict", json=payload)

    assert response.status_code == 400
