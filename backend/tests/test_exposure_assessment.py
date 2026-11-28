"""
Unit Tests for Exposure Assessment Engine
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition
"""
import pytest
from app.schemas.recovery import ExposureCategory, ExposureSeverity, RecoveryUrgency
from app.agent.exposure_assessor import ExposureAssessor


def test_exposure_message_received_only():
    """Scenario A: Message received only, no link clicked or information entered."""
    res = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.RECEIVED_MESSAGE_ONLY.value],
        opened_link=False,
        submitted_information=False,
        made_payment=False,
    )
    assert res.exposure_severity == ExposureSeverity.NONE_REPORTED
    assert res.recovery_urgency == RecoveryUrgency.ROUTINE
    assert "RULE-EXP-NONE-MSG" in res.triggered_rules
    assert "minimal" in res.explanation.lower()


def test_exposure_clicked_link_only():
    """Scenario B: Link opened, but no credentials or info submitted."""
    res = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.CLICKED_LINK_ONLY.value],
        opened_link=True,
        submitted_information=False,
    )
    assert res.exposure_severity == ExposureSeverity.LOW
    assert res.recovery_urgency == RecoveryUrgency.ROUTINE
    assert "RULE-EXP-LOW-CLICK" in res.triggered_rules or "RULE-EXP-LOW-BASIC" in res.triggered_rules


def test_exposure_nic_identity():
    """Scenario C: Personal NIC / contact identity submitted."""
    res = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.ENTERED_NIC_IDENTITY.value],
        submitted_information=True,
    )
    assert res.exposure_severity == ExposureSeverity.MODERATE
    assert res.recovery_urgency == RecoveryUrgency.ROUTINE
    assert any("RULE-EXP-MOD" in r for r in res.triggered_rules)


def test_exposure_banking_credentials():
    """Scenario D: Online or mobile banking login credentials entered."""
    res = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.ENTERED_BANKING_CREDENTIALS.value],
        submitted_information=True,
    )
    assert res.exposure_severity == ExposureSeverity.CRITICAL
    assert res.recovery_urgency == RecoveryUrgency.IMMEDIATE


def test_exposure_card_details_recent():
    """Scenario E1: Card details entered just now -> IMMEDIATE urgency."""
    res = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.ENTERED_CARD_DETAILS.value],
        incident_timing="just_now",
        submitted_information=True,
    )
    assert res.exposure_severity == ExposureSeverity.HIGH
    assert res.recovery_urgency == RecoveryUrgency.IMMEDIATE


def test_exposure_card_details_past():
    """Scenario E2: Card details entered > 24 hours ago -> URGENT."""
    res = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.ENTERED_CARD_DETAILS.value],
        incident_timing="more_than_24_hours_ago",
        submitted_information=True,
    )
    assert res.exposure_severity == ExposureSeverity.HIGH
    assert res.recovery_urgency == RecoveryUrgency.URGENT


def test_exposure_otp_shared():
    """Scenario F: SMS verification code / OTP shared -> CRITICAL and IMMEDIATE."""
    res = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.SHARED_OTP_CODE.value],
        submitted_information=True,
    )
    assert res.exposure_severity == ExposureSeverity.CRITICAL
    assert res.recovery_urgency == RecoveryUrgency.IMMEDIATE


def test_exposure_unauthorized_transactions():
    """Scenario G: Unauthorized charges observed -> CRITICAL and IMMEDIATE."""
    res = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.OBSERVED_UNAUTHORIZED_TRANSACTIONS.value],
        observed_unauthorized=True,
    )
    assert res.exposure_severity == ExposureSeverity.CRITICAL
    assert res.recovery_urgency == RecoveryUrgency.IMMEDIATE


def test_exposure_remote_access():
    """Scenario H: Remote access granted (AnyDesk) -> CRITICAL and IMMEDIATE."""
    res = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.GRANTED_REMOTE_ACCESS.value],
        submitted_information=True,
    )
    assert res.exposure_severity == ExposureSeverity.CRITICAL
    assert res.recovery_urgency == RecoveryUrgency.IMMEDIATE


def test_exposure_unsure():
    """Scenario I: Unsure what was exposed -> UNKNOWN severity, URGENT."""
    res = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.UNSURE_EXPOSURE.value],
    )
    assert res.exposure_severity == ExposureSeverity.UNKNOWN
    assert res.recovery_urgency == RecoveryUrgency.URGENT
    assert len(res.missing_information) > 0


def test_exposure_multiple_simultaneous_categories():
    """Multiple categories: highest severity and urgency win."""
    res = ExposureAssessor.assess(
        exposure_categories=[
            ExposureCategory.CLICKED_LINK_ONLY.value,
            ExposureCategory.ENTERED_NAME_CONTACT.value,
            ExposureCategory.ENTERED_CARD_DETAILS.value,
            ExposureCategory.SHARED_OTP_CODE.value,
        ],
        submitted_information=True,
    )
    # OTP is CRITICAL, so overall severity must be CRITICAL
    assert res.exposure_severity == ExposureSeverity.CRITICAL
    assert res.recovery_urgency == RecoveryUrgency.IMMEDIATE


def test_non_downgrading_guarantee():
    """Verified hostname or low ML risk does NOT downgrade critical exposure."""
    res = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.SHARED_OTP_CODE.value],
        submitted_information=True,
        ml_risk_level="low",
        hostname_status="verified_hostname",
    )
    assert res.exposure_severity == ExposureSeverity.CRITICAL
    assert res.recovery_urgency == RecoveryUrgency.IMMEDIATE
    assert "RULE-OVERRIDE-COMPROMISE-PRECEDENCE" in res.triggered_rules
    assert "remains high/critical" in res.explanation
