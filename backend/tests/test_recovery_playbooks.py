"""
Unit Tests for Recovery Playbooks Knowledge Base
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition
"""
import pytest
from app.services.recovery_playbook_service import get_recovery_playbook_service, RecoveryPlaybookService


@pytest.fixture(scope="module")
def playbook_service():
    return get_recovery_playbook_service()


def test_playbooks_loading_success(playbook_service):
    """Verify playbooks JSON loads and indexes 12 playbooks."""
    assert playbook_service.is_ready is True
    status = playbook_service.get_status()
    assert status["ready"] is True
    assert status["total_playbooks"] >= 12
    assert status["version"] == "1.0.0"


def test_playbook_schema_integrity(playbook_service):
    """Verify every playbook has required fields, actions, and evidence."""
    playbooks = playbook_service.get_all_playbooks()
    assert len(playbooks) >= 12

    required_fields = [
        "playbook_id",
        "title",
        "applicable_exposure_categories",
        "urgency",
        "action_templates",
        "evidence_ids",
        "authoritative_source_urls",
        "verified_at",
        "review_due_at",
    ]

    for pb in playbooks:
        for f in required_fields:
            assert f in pb, f"Playbook '{pb.get('playbook_id')}' missing field '{f}'"
        assert len(pb["action_templates"]) > 0, f"Playbook '{pb['playbook_id']}' has no actions"
        assert len(pb["evidence_ids"]) > 0, f"Playbook '{pb['playbook_id']}' has no evidence citations"


def test_find_playbooks_by_exposure_categories(playbook_service):
    """Verify exposure categories match relevant playbooks."""
    # Card details should match card exposure playbook
    card_pbs = playbook_service.find_playbooks_for_exposure(["entered_card_details"])
    assert any(pb["playbook_id"] == "PLAYBOOK-06-CARD-EXPOSURE" for pb in card_pbs)

    # OTP should match OTP exposure playbook
    otp_pbs = playbook_service.find_playbooks_for_exposure(["shared_otp_code"])
    assert any(pb["playbook_id"] == "PLAYBOOK-07-OTP-PIN-EXPOSURE" for pb in otp_pbs)

    # APK app should match malicious app playbook
    app_pbs = playbook_service.find_playbooks_for_exposure(["installed_app"])
    assert any(pb["playbook_id"] == "PLAYBOOK-09-MALICIOUS-APP" for pb in app_pbs)


def test_missing_playbook_file_handling():
    """Verify graceful handling when playbook file does not exist."""
    from pathlib import Path
    bad_service = RecoveryPlaybookService(playbooks_path=Path("non_existent_file.json"))
    assert bad_service.is_ready is False
    status = bad_service.get_status()
    assert status["ready"] is False
