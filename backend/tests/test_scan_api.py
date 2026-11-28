"""
Automated Pytest Suite for FastAPI URL Scanner Endpoint
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Verifies:
- Valid HTTP and HTTPS URL scanning
- Schemeless URL normalization and handling
- Rejection of unsupported schemes, control characters, empty, and oversized inputs
- Real model integration and output schema compliance
- Deterministic threshold boundary tests with mocks
- Model singleton caching across requests
- Separate model readiness probe and HTTP 503 failure handling
- Zero network socket requests guarantee
- Health check and root regression
"""
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.services.phishing_service import get_phishing_service, PhishingPredictionService


@pytest.fixture(scope="module")
def client():
    """Shared FastAPI TestClient instance."""
    return TestClient(app)


# ---------------------------------------------------------------------------
# 1. Real Model Integration Tests
# ---------------------------------------------------------------------------

def test_scan_valid_https_url(client):
    """Verify scanning a valid HTTPS URL returns 200 OK and expected schema."""
    response = client.post("/api/v1/scan-url", json={"url": "https://www.gov.lk"})
    assert response.status_code == 200
    data = response.json()

    assert data["hostname"] == "www.gov.lk"
    assert isinstance(data["phishing_probability"], float)
    assert 0.0 <= data["phishing_probability"] <= 1.0
    assert data["risk_level"] in ("low", "suspicious", "high")
    assert data["prediction"] in ("legitimate", "phishing")
    assert "GovLink Rescue AI" in data["model_name"]
    assert data["model_version"] == "1.0.0"
    assert isinstance(data["risk_indicators"], list)
    assert data["verification_status"] in ("verified_hostname", "unknown_hostname")
    assert "ML-based risk estimate" in data["disclaimer"]


def test_scan_valid_http_url(client):
    """Verify scanning an HTTP URL flags the plain HTTP indicator."""
    response = client.post("/api/v1/scan-url", json={"url": "http://example.org/test"})
    assert response.status_code == 200
    data = response.json()

    assert data["hostname"] == "example.org"
    assert any("HTTP" in ind for ind in data["risk_indicators"])


def test_scan_fictional_suspicious_url_actual_prediction(client):
    """
    Verify scanning a fictional suspicious URL returns 200 OK.
    Reports actual model prediction without hardcoded assumptions.
    """
    fictional_url = "http://govpay-trafficfines-online.com/pay"
    response = client.post("/api/v1/scan-url", json={"url": fictional_url})
    assert response.status_code == 200
    data = response.json()

    # The actual prediction is recorded from the trained model
    assert data["hostname"] == "govpay-trafficfines-online.com"
    assert data["risk_level"] in ("low", "suspicious", "high")
    assert 0.0 <= data["phishing_probability"] <= 1.0
    assert len(data["risk_indicators"]) > 0


def test_scan_schemeless_url_normalization(client):
    """Verify URLs without an explicit scheme are normalized and parsed correctly."""
    response = client.post("/api/v1/scan-url", json={"url": "govpay-fine.example/pay"})
    assert response.status_code == 200
    data = response.json()
    assert data["hostname"] == "govpay-fine.example"
    assert data["verification_status"] in ("verified_hostname", "unknown_hostname")


def test_scan_punycode_hostname(client):
    """Verify internationalized/punycode hostnames are processed safely."""
    response = client.post("/api/v1/scan-url", json={"url": "http://xn--g0v-ppa.example.com/portal"})
    assert response.status_code == 200
    data = response.json()
    assert "xn--g0v-ppa.example.com" in data["hostname"]
    assert any("Punycode" in ind for ind in data["risk_indicators"])


# ---------------------------------------------------------------------------
# 2. Input Validation and Security Tests
# ---------------------------------------------------------------------------

def test_reject_empty_url(client):
    """Verify empty string URL returns 422 Unprocessable Entity."""
    response = client.post("/api/v1/scan-url", json={"url": ""})
    assert response.status_code == 422


def test_reject_whitespace_url(client):
    """Verify whitespace-only URL returns 422 Unprocessable Entity."""
    response = client.post("/api/v1/scan-url", json={"url": "   "})
    assert response.status_code == 422


def test_reject_control_characters(client):
    """Verify URLs containing control characters are rejected."""
    for bad_char in ["\n", "\r", "\t", "\x00"]:
        response = client.post("/api/v1/scan-url", json={"url": f"https://example.com/{bad_char}path"})
        assert response.status_code == 422


def test_reject_unsupported_schemes(client):
    """Verify non-HTTP(S) schemes return 422 Unprocessable Entity."""
    unsupported = [
        "ftp://files.example.com/download",
        "javascript:alert(1)",
        "data:text/html,<script>",
        "file:///etc/passwd",
        "mailto:user@example.com",
    ]
    for bad_url in unsupported:
        response = client.post("/api/v1/scan-url", json={"url": bad_url})
        assert response.status_code == 422


def test_reject_oversized_url(client):
    """Verify URLs exceeding 2048 characters are rejected."""
    oversized = "https://example.com/" + ("a" * 2050)
    response = client.post("/api/v1/scan-url", json={"url": oversized})
    assert response.status_code == 422


def test_error_response_does_not_leak_sensitive_url(client):
    """Verify validation error messages do not echo back raw sensitive parameters."""
    sensitive_url = "ftp://bank.example.com/transfer?token=SECRET_AUTH_KEY_12345"
    response = client.post("/api/v1/scan-url", json={"url": sensitive_url})
    assert response.status_code == 422
    response_text = response.text
    assert "SECRET_AUTH_KEY_12345" not in response_text


# ---------------------------------------------------------------------------
# 3. Deterministic Mock Threshold and Boundary Tests
# ---------------------------------------------------------------------------

def test_deterministic_low_risk_boundary(client):
    """Verify deterministic low-risk threshold mapping using a mock."""
    mock_prediction = {
        "url": "https://mock.example",
        "is_valid": True,
        "predicted_label": 0,
        "classification": "legitimate",
        "phishing_probability": 0.12,
        "risk_score_percent": 12.0,
        "risk_tier": "LOW",
        "guidance": "Low risk",
        "contributing_factors": [],
        "domain_group": "example",
        "features": {},
    }
    with patch("app.services.phishing_service.PhishingURLPredictor.predict", return_value=mock_prediction):
        response = client.post("/api/v1/scan-url", json={"url": "https://mock.example"})
        assert response.status_code == 200
        data = response.json()
        assert data["risk_level"] == "low"
        assert data["prediction"] == "legitimate"
        assert data["phishing_probability"] == 0.12


def test_deterministic_suspicious_risk_boundary(client):
    """Verify deterministic suspicious-risk threshold mapping using a mock."""
    mock_prediction = {
        "url": "https://mock.example",
        "is_valid": True,
        "predicted_label": 0,
        "classification": "suspicious",
        "phishing_probability": 0.45,
        "risk_score_percent": 45.0,
        "risk_tier": "SUSPICIOUS",
        "guidance": "Suspicious",
        "contributing_factors": ["Moderate indicator"],
        "domain_group": "example",
        "features": {},
    }
    with patch("app.services.phishing_service.PhishingURLPredictor.predict", return_value=mock_prediction):
        response = client.post("/api/v1/scan-url", json={"url": "https://mock.example"})
        assert response.status_code == 200
        data = response.json()
        assert data["risk_level"] == "suspicious"
        assert data["phishing_probability"] == 0.45


def test_deterministic_high_risk_boundary(client):
    """Verify deterministic high-risk threshold mapping using a mock."""
    mock_prediction = {
        "url": "http://mock-scam.example",
        "is_valid": True,
        "predicted_label": 1,
        "classification": "phishing",
        "phishing_probability": 0.88,
        "risk_score_percent": 88.0,
        "risk_tier": "HIGH",
        "guidance": "High risk",
        "contributing_factors": ["High-risk indicator"],
        "domain_group": "example",
        "features": {},
    }
    with patch("app.services.phishing_service.PhishingURLPredictor.predict", return_value=mock_prediction):
        response = client.post("/api/v1/scan-url", json={"url": "http://mock-scam.example"})
        assert response.status_code == 200
        data = response.json()
        assert data["risk_level"] == "high"
        assert data["prediction"] == "phishing"
        assert data["phishing_probability"] == 0.88


# ---------------------------------------------------------------------------
# 4. Service Architecture, Readiness, and Failure Tests
# ---------------------------------------------------------------------------

def test_model_service_singleton():
    """Verify get_phishing_service returns a singleton instance."""
    s1 = get_phishing_service()
    s2 = get_phishing_service()
    assert s1 is s2


def test_model_readiness_probe(client):
    """Verify the separate model readiness endpoint returns 200 OK when ready."""
    response = client.get("/api/v1/scan-url/readiness")
    assert response.status_code == 200
    data = response.json()
    assert data["ready"] is True
    assert data["status"] == "ready"
    assert data["model_name"] == "GovLink Rescue AI - Phishing URL Detector"
    assert data["model_version"] == "1.0.0"


def test_model_unavailable_returns_503(client):
    """Verify endpoint returns HTTP 503 when model service is not ready."""
    with patch.object(PhishingPredictionService, "is_ready", new_callable=lambda: property(lambda self: False)):
        response = client.post("/api/v1/scan-url", json={"url": "https://www.gov.lk"})
        assert response.status_code == 503
        data = response.json()
        assert "unavailable" in data["detail"].lower()


# ---------------------------------------------------------------------------
# 5. Zero Network Requests & Regression Tests
# ---------------------------------------------------------------------------

def test_zero_network_calls_during_api_scan(client):
    """Verify scan endpoint never makes outgoing HTTP or socket network calls."""
    def block_network(*args, **kwargs):
        raise AssertionError("Network socket connection attempted during URL scan!")

    with patch("socket.create_connection", side_effect=block_network), \
         patch("socket.getaddrinfo", side_effect=block_network), \
         patch("urllib.request.urlopen", side_effect=block_network):
        
        response = client.post("/api/v1/scan-url", json={"url": "http://unreachable-external-domain.test/pay"})
        assert response.status_code == 200


def test_health_check_regression(client):
    """Verify existing health check endpoint remains fully functional."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data


def test_root_endpoint_updated(client):
    """Verify root endpoint exposes the new scan endpoint and model readiness."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["scan_endpoint"] == "/api/v1/scan-url"
    assert data["model_readiness"] == "/api/v1/scan-url/readiness"
