"""
Unit Tests for Recovery Plan Generator
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition
"""
import pytest
from app.schemas.recovery import ExposureCategory, RecoveryUrgency, TaskStatus
from app.agent.exposure_assessor import ExposureAssessor
from app.agent.planner import RecoveryPlanner


def test_plan_generation_priority_ordering():
    """Verify immediate containment tasks appear before routine tasks."""
    assessment = ExposureAssessor.assess(
        exposure_categories=[
            ExposureCategory.ENTERED_CARD_DETAILS.value,
            ExposureCategory.SHARED_OTP_CODE.value,
        ],
        incident_timing="just_now",
        submitted_information=True,
    )
    tasks = RecoveryPlanner.generate_plan(
        assessment=assessment,
        incident_context={"incident_timing": "just_now"},
    )
    assert len(tasks) > 0

    # First task must be IMMEDIATE urgency and priority 1
    first_task = tasks[0]
    assert first_task.urgency == RecoveryUrgency.IMMEDIATE
    assert first_task.priority == 1
    assert "bank" in first_task.task_title.lower() or "card" in first_task.task_title.lower() or "otp" in first_task.task_title.lower()


def test_plan_dependency_ordering():
    """Verify dependent tasks appear after their dependency tasks."""
    assessment = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.ENTERED_ACCOUNT_CREDENTIALS.value],
        submitted_information=True,
    )
    tasks = RecoveryPlanner.generate_plan(assessment=assessment, incident_context={})
    
    task_indices = {t.task_id: idx for idx, t in enumerate(tasks)}
    # ACT-ACC-02 depends on ACT-ACC-01
    if "ACT-ACC-02" in task_indices and "ACT-ACC-01" in task_indices:
        assert task_indices["ACT-ACC-01"] < task_indices["ACT-ACC-02"]


def test_plan_deduplication():
    """Verify identical actions are not duplicated across multiple playbooks."""
    # Both card exposure and unauthorized transactions trigger incident reporting
    assessment = ExposureAssessor.assess(
        exposure_categories=[
            ExposureCategory.ENTERED_CARD_DETAILS.value,
            ExposureCategory.OBSERVED_UNAUTHORIZED_TRANSACTIONS.value,
        ],
        observed_unauthorized=True,
    )
    tasks = RecoveryPlanner.generate_plan(assessment=assessment, incident_context={})
    task_ids = [t.task_id for t in tasks]
    assert len(task_ids) == len(set(task_ids)), "Duplicate task IDs detected in recovery plan"


def test_plan_customization_with_bank_name():
    """Verify citizen-provided bank name is inserted into task title and description."""
    assessment = ExposureAssessor.assess(
        exposure_categories=[ExposureCategory.ENTERED_CARD_DETAILS.value],
        submitted_information=True,
    )
    tasks = RecoveryPlanner.generate_plan(
        assessment=assessment,
        incident_context={},
        bank_name="Commercial Bank of Ceylon",
    )
    bank_tasks = [t for t in tasks if "commercial bank" in t.task_title.lower() or "commercial bank" in t.task_description.lower()]
    assert len(bank_tasks) > 0


def test_alternative_action_selection():
    """Verify designated alternative action is retrieved for blocked tasks."""
    alt = RecoveryPlanner.select_alternative_action("ACT-CRD-01")
    assert alt is not None
    assert alt.task_id == "ACT-CRD-ALT-APP"
    assert "app" in alt.task_title.lower()
