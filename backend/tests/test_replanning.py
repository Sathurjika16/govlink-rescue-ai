"""
Unit Tests for Dynamic Replanning Engine
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition
"""
import pytest
from app.schemas.recovery import ExposureCategory, TaskStatus, ExposureSeverity, RecoveryUrgency
from app.agent.state import AgentSessionState
from app.agent.exposure_assessor import ExposureAssessor
from app.agent.planner import RecoveryPlanner
from app.agent.replanner import RecoveryReplanner


@pytest.fixture
def base_card_session():
    """Session where citizen entered card details."""
    state = AgentSessionState()
    state.incident_context = {"incident_timing": "just_now", "bank_name": "Bank of Ceylon"}
    state.exposure_categories = [ExposureCategory.ENTERED_CARD_DETAILS.value]
    
    assessment = ExposureAssessor.assess(
        exposure_categories=state.exposure_categories,
        incident_timing="just_now",
        submitted_information=True,
    )
    state.exposure_assessment = assessment
    state.recovery_tasks = RecoveryPlanner.generate_plan(assessment, state.incident_context)
    return state


def test_replan_for_blocked_bank_contact(base_card_session):
    """Scenario 1: Primary bank hotline blocked -> alternative mobile app task injected."""
    initial_version = base_card_session.plan_version
    initial_task_count = len(base_card_session.recovery_tasks)

    # Block ACT-CRD-01 (Call official bank hotline)
    updated = RecoveryReplanner.handle_feedback(
        state=base_card_session,
        task_id="ACT-CRD-01",
        new_status="BLOCKED",
        feedback_reason="Card center phone number was busy",
    )

    assert updated is True
    assert base_card_session.plan_version == initial_version + 1
    assert base_card_session.replan_count == 1
    assert "ACT-CRD-01" in base_card_session.blocked_task_ids

    # Alternative task ACT-CRD-ALT-APP must be injected
    task_ids = [t.task_id for t in base_card_session.recovery_tasks]
    assert "ACT-CRD-ALT-APP" in task_ids
    assert len(base_card_session.recovery_tasks) > initial_task_count


def test_replan_for_new_otp_exposure():
    """Scenario 2: Citizen initially clicked link only, then reveals they shared an OTP."""
    state = AgentSessionState()
    state.incident_context = {"incident_timing": "just_now"}
    state.exposure_categories = [ExposureCategory.CLICKED_LINK_ONLY.value]

    assessment = ExposureAssessor.assess(state.exposure_categories, incident_timing="just_now")
    state.exposure_assessment = assessment
    state.recovery_tasks = RecoveryPlanner.generate_plan(assessment, state.incident_context)
    assert state.exposure_assessment.exposure_severity == ExposureSeverity.LOW

    # Citizen now reports they also shared an OTP
    updated = RecoveryReplanner.handle_feedback(
        state=state,
        task_id=state.recovery_tasks[0].task_id,
        new_status="IN_PROGRESS",
        new_exposures=[ExposureCategory.SHARED_OTP_CODE.value],
    )

    assert updated is True
    assert state.plan_version == 2
    assert state.exposure_assessment.exposure_severity == ExposureSeverity.CRITICAL
    assert state.exposure_assessment.recovery_urgency == RecoveryUrgency.IMMEDIATE

    # Emergency OTP tasks must now be in plan
    task_ids = [t.task_id for t in state.recovery_tasks]
    assert any("OTP" in tid for tid in task_ids)


def test_replan_for_new_financial_loss(base_card_session):
    """Scenario 3: Citizen observes an unauthorized deduction -> dispute tasks added."""
    updated = RecoveryReplanner.handle_feedback(
        state=base_card_session,
        task_id="ACT-CRD-02",
        new_status="IN_PROGRESS",
        new_financial_loss=True,
    )

    assert updated is True
    assert base_card_session.plan_version == 2
    assert base_card_session.incident_context["observed_unauthorized_activity"] is True

    # Transaction dispute task ACT-TX-01 and Police complaint ACT-TX-03 must be in plan
    task_ids = [t.task_id for t in base_card_session.recovery_tasks]
    assert "ACT-TX-01" in task_ids
    assert "ACT-TX-03" in task_ids


def test_completed_tasks_preserved_during_replanning(base_card_session):
    """Verify tasks marked COMPLETED are preserved when replanning occurs."""
    # Complete ACT-CRD-02
    RecoveryReplanner.handle_feedback(
        state=base_card_session,
        task_id="ACT-CRD-02",
        new_status="COMPLETED",
    )
    assert "ACT-CRD-02" in base_card_session.completed_task_ids

    # Now trigger replan via new financial loss
    RecoveryReplanner.handle_feedback(
        state=base_card_session,
        task_id="ACT-CRD-01",
        new_status="IN_PROGRESS",
        new_financial_loss=True,
    )

    # ACT-CRD-02 must still be present and COMPLETED
    crd_02 = next((t for t in base_card_session.recovery_tasks if t.task_id == "ACT-CRD-02"), None)
    assert crd_02 is not None
    assert crd_02.status == TaskStatus.COMPLETED


def test_idempotent_duplicate_feedback(base_card_session):
    """Verify duplicate feedback does not trigger duplicate replanning."""
    # Complete a task
    res1 = RecoveryReplanner.handle_feedback(
        state=base_card_session,
        task_id="ACT-CRD-02",
        new_status="COMPLETED",
    )
    # Resubmitting identical completion should not change plan version
    v_before = base_card_session.plan_version
    res2 = RecoveryReplanner.handle_feedback(
        state=base_card_session,
        task_id="ACT-CRD-02",
        new_status="COMPLETED",
    )
    assert res2 is False
    assert base_card_session.plan_version == v_before


def test_unavailable_alternative_graceful_handling(base_card_session):
    """Verify that blocking a task without designated alternative maintains state stability."""
    # Find a task without alternative (e.g. ACT-REP-01 or ACT-CRD-02)
    target_id = "ACT-REP-01"
    # Ensure ACT-REP-01 is in plan
    task_ids = [t.task_id for t in base_card_session.recovery_tasks]
    if target_id in task_ids:
        updated = RecoveryReplanner.handle_feedback(
            state=base_card_session,
            task_id=target_id,
            new_status="BLOCKED",
            feedback_reason="branch_closed_or_inaccessible",
        )
        assert target_id in base_card_session.blocked_task_ids
        assert len(base_card_session.recovery_tasks) > 0


def test_max_replan_cap_prevents_loop(base_card_session):
    """Verify that replanning halts when MAX_REPLAN_COUNT is exceeded."""
    base_card_session.replan_count = RecoveryReplanner.MAX_REPLAN_COUNT
    v_before = base_card_session.plan_version

    updated = RecoveryReplanner.handle_feedback(
        state=base_card_session,
        task_id=base_card_session.recovery_tasks[0].task_id,
        new_status="BLOCKED",
        feedback_reason="call_center_queue_long",
    )
    assert updated is False
    assert base_card_session.plan_version == v_before


def test_containment_priority_over_transaction_dispute():
    """Verify that containment (ACT-CRD-01 / ACT-BNK-01) remains Priority 1 and is not displaced by ACT-TX-01."""
    state = AgentSessionState()
    state.incident_context = {"bank_name": "Commercial Bank", "transaction_type": "debit_card"}
    state.exposure_categories = [
        ExposureCategory.ENTERED_CARD_DETAILS.value,
        ExposureCategory.OBSERVED_UNAUTHORIZED_TRANSACTIONS.value,
    ]
    assessment = ExposureAssessor.assess(
        exposure_categories=state.exposure_categories,
        submitted_information=True,
        made_payment=False,
        observed_unauthorized=True,
        transaction_type="debit_card",
    )
    plan = RecoveryPlanner.generate_plan(assessment, state.incident_context, bank_name="Commercial Bank")
    
    # Priority 1 must be containment (freeze card ACT-CRD-01)
    assert plan[0].task_id == "ACT-CRD-01"
    assert plan[0].priority == 1
    assert plan[0].urgency == RecoveryUrgency.IMMEDIATE

    # Dispute task ACT-TX-01 must be present but must NOT displace containment
    tx_tasks = [t for t in plan if t.task_id == "ACT-TX-01"]
    assert len(tx_tasks) == 1
    assert tx_tasks[0].priority == 2


def test_playbook_evidence_freshness_due_dates():
    """Verify that all recovery playbooks track evidence IDs, verification dates, and future review due dates."""
    from app.services.recovery_playbook_service import get_recovery_playbook_service
    pb_svc = get_recovery_playbook_service()
    playbooks = pb_svc.get_all_playbooks()
    
    for pb in playbooks:
        assert "evidence_ids" in pb and len(pb["evidence_ids"]) > 0
        assert "verified_at" in pb and pb["verified_at"] >= "2026-11-28"
        assert "review_due_at" in pb and pb["review_due_at"] > pb["verified_at"]
