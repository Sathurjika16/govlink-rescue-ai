"""
Unit Tests for Agent Safety, Privacy & Security Boundaries
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition
"""
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app
from app.schemas.recovery import validate_no_sensitive_values

client = TestClient(app)


def test_zero_network_calls_during_recovery_planning():
    """Verify agent tools execute strictly with zero external socket/HTTP connections."""
    def block_network(*args, **kwargs):
        raise AssertionError("Outbound socket connection attempted during agent recovery planning!")

    with patch("socket.create_connection", side_effect=block_network), \
         patch("socket.getaddrinfo", side_effect=block_network), \
         patch("urllib.request.urlopen", side_effect=block_network):

        # Full recovery cycle
        create_res = client.post("/api/v1/recovery/sessions", json={"communication_channel": "sms"})
        assert create_res.status_code == 201
        sid = create_res.json()["session_id"]

        assess_res = client.post(f"/api/v1/recovery/sessions/{sid}/assessment", json={
            "exposure_categories": ["entered_card_details", "shared_otp_code"],
            "submitted_information": True,
        })
        assert assess_res.status_code == 200


def test_sensitive_card_number_rejection():
    """Verify validator rejects raw 16-digit card numbers in free text."""
    with pytest.raises(ValueError, match="Privacy rejection"):
        validate_no_sensitive_values("My card number is 4532 1234 5678 9012")

    with pytest.raises(ValueError, match="Privacy rejection"):
        validate_no_sensitive_values("1234567890123456")


def test_sensitive_otp_code_rejection():
    """Verify validator rejects explicit OTP strings in free text."""
    with pytest.raises(ValueError, match="Privacy rejection"):
        validate_no_sensitive_values("The OTP code was 492817")

    with pytest.raises(ValueError, match="Privacy rejection"):
        validate_no_sensitive_values("PIN: 9821")


def test_api_rejects_card_number_in_session_create():
    """Verify API returns 422 when raw card number is submitted in initial_notes."""
    payload = {
        "communication_channel": "sms",
        "initial_notes": "Entered card 4532123456789012 on the site",
    }
    res = client.post("/api/v1/recovery/sessions", json=payload)
    assert res.status_code == 422
    data = res.json()
    # Confirm raw card number is not reflected in error detail
    assert "4532123456789012" not in str(data)


def test_disclaimer_present_in_session_state():
    """Verify legal and safety disclaimer is explicitly attached to agent session output."""
    res = client.post("/api/v1/recovery/sessions", json={})
    data = res.json()
    assert "limitations" in data
    assert "does not execute banking operations" in data["limitations"]
