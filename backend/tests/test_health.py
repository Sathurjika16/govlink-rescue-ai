"""
Pytest Suite - Backend Health Check Tests
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Verify root endpoint responds with status 200 and valid links."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "Welcome to GovLink Rescue AI API" in data["message"]
    assert data["version"] == "0.1.0"


def test_api_v1_health_endpoint():
    """Verify /api/v1/health endpoint reports healthy status."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "GovLink Rescue AI Backend"
    assert data["environment"] == "development"
    assert "timestamp" in data


def test_convenience_health_endpoint():
    """Verify /health alias endpoint reports healthy status."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
