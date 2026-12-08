from fastapi.testclient import TestClient

from app.main import app


def test_health() -> None:
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json()["service"] == "routelens-api"


def test_meta_exposes_provenance_modes() -> None:
    response = TestClient(app).get("/api/v1/meta")
    assert response.status_code == 200
    assert "demo" in response.json()["supported_sources"]
