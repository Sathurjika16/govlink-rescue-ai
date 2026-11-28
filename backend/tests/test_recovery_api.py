"""
Integration Tests for Recovery API Endpoints
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_api_create_recovery_session_with_url():
    """Verify session creation with scanned URL evaluates ML and registry context."""
    payload = {
        "url": "http://govpay-fake-scam.com/pay",
        "claimed_service": "govpay_traffic_fines",
        "communication_channel": "sms",
        "incident_timing": "just_now",
        "opened_message_or_link": True,
    }
    response = client.post("/api/v1/recovery/sessions", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "session_id" in data
    assert data["current_agent_state"] == "COLLECTING_INFORMATION"
    assert data["ml_assessment"] is not None
    assert data["official_verification"] is not None


def test_api_create_recovery_session_without_url():
    """Verify session creation without a URL works seamlessly (offline / phone scam)."""
    payload = {
        "url": None,
        "communication_channel": "phone_call",
        "incident_timing": "within_last_hour",
        "opened_message_or_link": False,
    }
    response = client.post("/api/v1/recovery/sessions", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["session_id"] is not None
    assert data["ml_assessment"] is None
    assert data["current_agent_state"] == "COLLECTING_INFORMATION"


def test_api_exposure_assessment_and_plan_generation():
    """Verify submitting exposure questionnaire generates prioritized tasks."""
    # 1. Create session
    create_res = client.post("/api/v1/recovery/sessions", json={"communication_channel": "sms"})
    sid = create_res.json()["session_id"]

    # 2. Submit assessment
    assess_payload = {
        "exposure_categories": ["entered_card_details", "shared_otp_code"],
        "opened_message_or_link": True,
        "submitted_information": True,
        "made_payment": False,
        "downloaded_app": False,
        "observed_unauthorized_activity": False,
        "bank_name": "Bank of Ceylon",
    }
    assess_res = client.post(f"/api/v1/recovery/sessions/{sid}/assessment", json=assess_payload)
    assert assess_res.status_code == 200
    data = assess_res.json()

    assert data["current_agent_state"] == "AWAITING_USER_ACTION"
    assert data["exposure_assessment"]["exposure_severity"] == "CRITICAL"
    assert data["exposure_assessment"]["recovery_urgency"] == "IMMEDIATE"
    assert len(data["recovery_tasks"]) > 0
    assert len(data["decision_history"]) >= 3


def test_api_task_feedback_and_replanning():
    """Verify task feedback updates status and triggers replanning on blocked actions."""
    # 1. Create and assess
    create_res = client.post("/api/v1/recovery/sessions", json={})
    sid = create_res.json()["session_id"]
    client.post(f"/api/v1/recovery/sessions/{sid}/assessment", json={
        "exposure_categories": ["entered_card_details"],
        "submitted_information": True,
    })

    # 2. Get active plan
    get_res = client.get(f"/api/v1/recovery/sessions/{sid}")
    tasks = get_res.json()["recovery_tasks"]
    first_task_id = tasks[0]["task_id"]

    # 3. Report first task as BLOCKED
    feedback_payload = {
        "task_id": first_task_id,
        "status": "BLOCKED",
        "feedback_reason": "Bank phone line unreachable",
        "new_financial_loss_reported": True,
    }
    fb_res = client.post(f"/api/v1/recovery/sessions/{sid}/feedback", json=feedback_payload)
    assert fb_res.status_code == 200
    updated_data = fb_res.json()

    assert updated_data["plan_version"] >= 2
    assert updated_data["replan_count"] >= 1
    assert first_task_id in updated_data["blocked_task_ids"]


def test_api_delete_session():
    """Verify session deletion purges in-memory session."""
    create_res = client.post("/api/v1/recovery/sessions", json={})
    sid = create_res.json()["session_id"]

    del_res = client.delete(f"/api/v1/recovery/sessions/{sid}")
    assert del_res.status_code == 204

    # Subsequent GET must return 404
    get_res = client.get(f"/api/v1/recovery/sessions/{sid}")
    assert get_res.status_code == 404


def test_api_recovery_status():
    """Verify GET /api/v1/recovery/status reports ready state and playbook count."""
    res = client.get("/api/v1/recovery/status")
    assert res.status_code == 200
    data = res.json()
    assert data["ready"] is True
    assert data["active_playbooks_count"] >= 12


def test_api_stale_state_version_rejection():
    """Verify optimistic concurrency: submitting feedback with stale expected_plan_version returns HTTP 409."""
    # 1. Create and assess session
    create_res = client.post("/api/v1/recovery/sessions", json={})
    sid = create_res.json()["session_id"]
    client.post(f"/api/v1/recovery/sessions/{sid}/assessment", json={
        "exposure_categories": ["entered_card_details"],
        "submitted_information": True,
    })
    sess = client.get(f"/api/v1/recovery/sessions/{sid}").json()
    active_version = sess["plan_version"]
    task_id = sess["recovery_tasks"][0]["task_id"]

    # 2. Submit feedback expecting version that is already stale (e.g. active_version - 1)
    stale_payload = {
        "task_id": task_id,
        "status": "BLOCKED",
        "feedback_reason": "call_center_queue_long",
        "expected_plan_version": active_version - 1,
    }
    stale_res = client.post(f"/api/v1/recovery/sessions/{sid}/feedback", json=stale_payload)
    assert stale_res.status_code == 409
    assert "Stale state version" in stale_res.json()["detail"]

    # 3. Submit feedback with correct active version -> succeeds
    fresh_payload = {
        "task_id": task_id,
        "status": "BLOCKED",
        "feedback_reason": "call_center_queue_long",
        "expected_plan_version": active_version,
    }
    fresh_res = client.post(f"/api/v1/recovery/sessions/{sid}/feedback", json=fresh_payload)
    assert fresh_res.status_code == 200
    assert fresh_res.json()["plan_version"] == active_version + 1


def test_api_invalid_task_id_rejection():
    """Verify that feedback on an invalid / non-existent task ID returns HTTP 404."""
    create_res = client.post("/api/v1/recovery/sessions", json={})
    sid = create_res.json()["session_id"]
    client.post(f"/api/v1/recovery/sessions/{sid}/assessment", json={
        "exposure_categories": ["clicked_link_only"],
    })

    invalid_payload = {
        "task_id": "NON-EXISTENT-TASK-999",
        "status": "BLOCKED",
        "feedback_reason": "other_obstacle",
    }
    res = client.post(f"/api/v1/recovery/sessions/{sid}/feedback", json=invalid_payload)
    assert res.status_code == 404
    assert "not in the active recovery plan" in res.json()["detail"]
