from fastapi.testclient import TestClient
from src.main import app

VALID_PAYLOAD = {
    "MedInc": 8.3252,
    "HouseAge": 41.0,
    "AveRooms": 6.984127,
    "AveBedrms": 1.02381,
    "Population": 322.0,
    "AveOccup": 2.555556,
    "Latitude": 37.88,
    "Longitude": -122.23,
}


def test_predict_success_or_503_if_model_missing():
    with TestClient(app) as client:
        resp = client.post("/lab/predict", json=VALID_PAYLOAD)

        # If CI doesn't have the model file, endpoint should return 503
        if resp.status_code == 503:
            assert resp.json()["detail"] == "Model not loaded."
            return

        assert resp.status_code == 200
        body = resp.json()
        assert "prediction" in body
        assert isinstance(body["prediction"], (int, float))


def test_predict_invalid_latitude():
    with TestClient(app) as client:
        bad = dict(VALID_PAYLOAD)
        bad["Latitude"] = 200.0
        resp = client.post("/lab/predict", json=bad)
        assert resp.status_code == 422


def test_predict_invalid_longitude():
    with TestClient(app) as client:
        bad = dict(VALID_PAYLOAD)
        bad["Longitude"] = -200.0
        resp = client.post("/lab/predict", json=bad)
        assert resp.status_code == 422