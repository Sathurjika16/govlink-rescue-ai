"""
Unit Tests for Agent State Machine & Session Management
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition
"""
import time
import pytest
from app.schemas.recovery import AgentStateEnum
from app.agent.state import AgentSessionState, InvalidStateTransitionError, validate_transition
from app.services.recovery_session_service import RecoverySessionService


def test_valid_state_transitions():
    """Verify normal progression through the agent lifecycle."""
    state = AgentSessionState()
    assert state.current_agent_state == AgentStateEnum.INITIALIZED

    # 1. INITIALIZED -> COLLECTING_INFORMATION
    state.transition_to(
        new_state=AgentStateEnum.COLLECTING_INFORMATION,
        triggering_event="START",
        tool_selected="init",
        rule_id="RULE-1",
        summary="Started intake",
    )
    assert state.current_agent_state == AgentStateEnum.COLLECTING_INFORMATION
    assert len(state.decision_history) == 1

    # 2. COLLECTING_INFORMATION -> ASSESSING_EXPOSURE
    state.transition_to(
        new_state=AgentStateEnum.ASSESSING_EXPOSURE,
        triggering_event="ANSWERS",
        tool_selected="assessor",
        rule_id="RULE-2",
        summary="Submitted answers",
    )
    assert state.current_agent_state == AgentStateEnum.ASSESSING_EXPOSURE

    # 3. ASSESSING_EXPOSURE -> GENERATING_PLAN
    state.transition_to(
        new_state=AgentStateEnum.GENERATING_PLAN,
        triggering_event="EVAL",
        tool_selected="planner",
        rule_id="RULE-3",
        summary="Generating plan",
    )
    assert state.current_agent_state == AgentStateEnum.GENERATING_PLAN

    # 4. GENERATING_PLAN -> AWAITING_USER_ACTION
    state.transition_to(
        new_state=AgentStateEnum.AWAITING_USER_ACTION,
        triggering_event="PLAN_DONE",
        tool_selected="present",
        rule_id="RULE-4",
        summary="Plan ready",
    )
    assert state.current_agent_state == AgentStateEnum.AWAITING_USER_ACTION

    # 5. AWAITING_USER_ACTION -> REPLANNING -> AWAITING_USER_ACTION
    state.transition_to(
        new_state=AgentStateEnum.REPLANNING,
        triggering_event="BLOCKED",
        tool_selected="replanner",
        rule_id="RULE-5",
        summary="Task blocked",
    )
    assert state.current_agent_state == AgentStateEnum.REPLANNING

    state.transition_to(
        new_state=AgentStateEnum.AWAITING_USER_ACTION,
        triggering_event="REPLAN_DONE",
        tool_selected="present",
        rule_id="RULE-6",
        summary="Replan ready",
    )
    assert state.current_agent_state == AgentStateEnum.AWAITING_USER_ACTION

    # 6. AWAITING_USER_ACTION -> RECOVERY_TASKS_COMPLETED
    state.transition_to(
        new_state=AgentStateEnum.RECOVERY_TASKS_COMPLETED,
        triggering_event="DONE",
        tool_selected="checker",
        rule_id="RULE-7",
        summary="All tasks confirmed",
    )
    assert state.current_agent_state == AgentStateEnum.RECOVERY_TASKS_COMPLETED


def test_invalid_state_transition_raises_error():
    """Verify illegal transitions are rejected."""
    state = AgentSessionState()
    assert state.current_agent_state == AgentStateEnum.INITIALIZED

    # Attempt illegal skip to RECOVERY_TASKS_COMPLETED
    with pytest.raises(InvalidStateTransitionError):
        state.transition_to(
            new_state=AgentStateEnum.RECOVERY_TASKS_COMPLETED,
            triggering_event="SKIP",
            tool_selected="none",
            rule_id="RULE-ILLEGAL",
            summary="Illegal skip",
        )


def test_session_service_crud_and_expiration():
    """Verify session creation, retrieval, deletion, and TTL expiration."""
    svc = RecoverySessionService()
    state = AgentSessionState()
    sid = state.session_id

    # Create
    created = svc.create_session(state)
    assert created.session_id == sid
    assert svc.count_active_sessions() == 1

    # Get
    retrieved = svc.get_session(sid)
    assert retrieved is not None
    assert retrieved.session_id == sid

    # Delete
    deleted = svc.delete_session(sid)
    assert deleted is True
    assert svc.get_session(sid) is None
    assert svc.count_active_sessions() == 0


def test_session_service_ttl_expiration():
    """Verify expired sessions are pruned."""
    svc = RecoverySessionService()
    svc.SESSION_TTL_SECONDS = 0.1  # Very short TTL for test
    state = AgentSessionState()
    sid = state.session_id

    svc.create_session(state)
    assert svc.get_session(sid) is not None

    time.sleep(0.15)
    # Access after expiration should return None
    assert svc.get_session(sid) is None
