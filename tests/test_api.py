import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp_server.main import app


client = TestClient(app)


def test_root_endpoint_discovery() -> None:
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Bharat Climate Sentinel"
    assert body["documentation"] == "/docs"


def test_health_endpoint_reports_temperature_and_services() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] in {"healthy", "degraded"}
    assert "temperature_model" in body["services"]


def test_temperature_status_endpoint() -> None:
    response = client.get("/temperature/models")
    assert response.status_code == 200
    assert response.json()["experimental"] is True


def test_temperature_prediction_endpoint_validates_coordinates() -> None:
    response = client.post(
        "/temperature/predict",
        json={
            "target_date": "2026-01-15",
            "latitude": 5.0,
            "longitude": 73.8,
            "tmax_c": 31.0,
            "tmin_c": 18.0,
            "tmax_lag1": 30.0,
            "tmin_lag1": 17.5,
        },
    )
    assert response.status_code == 422


def test_source_status_endpoint_discloses_synthetic_limitations() -> None:
    response = client.get("/sources/status")
    assert response.status_code == 200
    body = response.json()
    assert "sources" in body
    assert "limitations" in body
