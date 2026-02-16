"""
Tests unitaires — FastAPI endpoints
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import numpy as np


@pytest.fixture
def mock_model():
    model = MagicMock()
    model.predict.return_value = np.array([-1.0])  # anomalie
    return model


@pytest.fixture
def client(mock_model):
    with patch("src.api.main.model", mock_model):
        from src.api.main import app
        with TestClient(app) as c:
            yield c


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_predict_anomaly(client):
    resp = client.post("/predict", json={
        "entity_id": "entity_001",
        "features": [0.1, 0.9, 3.5, -2.1]
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["entity_id"] == "entity_001"
    assert "anomaly_score" in data
    assert "is_anomaly" in data


def test_predict_batch(client):
    resp = client.post("/predict/batch", json={
        "records": [
            {"entity_id": "e1", "features": [0.1, 0.2, 0.3]},
            {"entity_id": "e2", "features": [5.0, 9.0, 8.5]},
        ]
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2
    assert "anomalies" in data
    assert len(data["results"]) == 2


def test_predict_missing_features(client):
    resp = client.post("/predict", json={"entity_id": "e1"})
    assert resp.status_code == 422  # Validation error
