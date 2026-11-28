"""
GovLink Rescue AI - Agent State Model & Transitions
Team TriNex | InnovaX Agentic AI Competition

Maintains typed state for citizen recovery sessions.
- Validates explicit state machine transitions.
- Rejects arbitrary or out-of-order state mutations.
- Tracks versioning, decision trace history, and replan logs.
"""
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field

from app.schemas.recovery import (
    AgentStateEnum,
    ExposureSeverity,
    RecoveryUrgency,
    RecoveryTask,
    DecisionTraceRecord,
    ExposureAssessmentResponse,
)


class InvalidStateTransitionError(Exception):
    """Raised when an illegal state machine transition is attempted."""
    pass


# ---------------------------------------------------------------------------
# Permitted State Transitions Graph
# ---------------------------------------------------------------------------
VALID_TRANSITIONS: Dict[AgentStateEnum, List[AgentStateEnum]] = {
    AgentStateEnum.INITIALIZED: [
        AgentStateEnum.COLLECTING_INFORMATION,
        AgentStateEnum.ERROR,
    ],
    AgentStateEnum.COLLECTING_INFORMATION: [
        AgentStateEnum.ASSESSING_EXPOSURE,
        AgentStateEnum.ERROR,
    ],
    AgentStateEnum.ASSESSING_EXPOSURE: [
        AgentStateEnum.GENERATING_PLAN,
        AgentStateEnum.COLLECTING_INFORMATION,  # For conditional branching
        AgentStateEnum.ERROR,
    ],
    AgentStateEnum.GENERATING_PLAN: [
        AgentStateEnum.AWAITING_USER_ACTION,
        AgentStateEnum.ERROR,
    ],
    AgentStateEnum.AWAITING_USER_ACTION: [
        AgentStateEnum.REPLANNING,
        AgentStateEnum.RECOVERY_TASKS_COMPLETED,
        AgentStateEnum.FOLLOW_UP_REQUIRED,
        AgentStateEnum.ERROR,
    ],
    AgentStateEnum.REPLANNING: [
        AgentStateEnum.AWAITING_USER_ACTION,
        AgentStateEnum.RECOVERY_TASKS_COMPLETED,
        AgentStateEnum.ERROR,
    ],
    AgentStateEnum.RECOVERY_TASKS_COMPLETED: [
        AgentStateEnum.FOLLOW_UP_REQUIRED,
        AgentStateEnum.AWAITING_USER_ACTION,  # If new task is reported
    ],
    AgentStateEnum.FOLLOW_UP_REQUIRED: [
        AgentStateEnum.AWAITING_USER_ACTION,
    ],
    AgentStateEnum.ERROR: [
        AgentStateEnum.INITIALIZED,  # Reset only
    ],
}


def validate_transition(current_state: AgentStateEnum, next_state: AgentStateEnum) -> None:
    """
    Validates whether transitioning from current_state to next_state is legal.
    Raises InvalidStateTransitionError if illegal.
    """
    allowed = VALID_TRANSITIONS.get(current_state, [])
    if next_state not in allowed:
        raise InvalidStateTransitionError(
            f"Illegal agent state transition: '{current_state.value}' -> '{next_state.value}'. "
            f"Allowed next states: {[s.value for s in allowed]}"
        )


class AgentSessionState(BaseModel):
    """
    Complete state representation of an in-progress citizen recovery session.
    """
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    state_version: int = 1
    current_agent_state: AgentStateEnum = AgentStateEnum.INITIALIZED
    
    # Context
    incident_context: Dict[str, Any] = Field(default_factory=dict)
    ml_assessment: Optional[Dict[str, Any]] = None
    official_verification: Optional[Dict[str, Any]] = None
    
    # Exposure Evaluation
    exposure_categories: List[str] = Field(default_factory=list)
    exposure_assessment: Optional[ExposureAssessmentResponse] = None
    
    # Recovery Plan
    recovery_tasks: List[RecoveryTask] = Field(default_factory=list)
    completed_task_ids: List[str] = Field(default_factory=list)
    blocked_task_ids: List[str] = Field(default_factory=list)
    plan_version: int = 1
    replan_count: int = 0
    replan_reason: Optional[str] = None
    
    # Decision Audit Trace
    decision_history: List[DecisionTraceRecord] = Field(default_factory=list)
    
    limitations: str = (
        "GovLink Rescue AI is an agentic guidance assistant. It does not execute banking operations, "
        "cancel debit cards automatically, or guarantee financial recovery."
    )

    def transition_to(
        self,
        new_state: AgentStateEnum,
        triggering_event: str,
        tool_selected: str,
        rule_id: str,
        summary: str,
        evidence_ids: Optional[List[str]] = None,
    ) -> None:
        """
        Executes a validated state transition and records a decision trace log.
        """
        validate_transition(self.current_agent_state, new_state)
        now_iso = datetime.now(timezone.utc).isoformat()
        
        # Log trace
        record = DecisionTraceRecord(
            decision_id=f"DEC-{len(self.decision_history) + 1:03d}",
            timestamp=now_iso,
            previous_state=self.current_agent_state.value,
            new_state=new_state.value,
            triggering_event=triggering_event,
            tool_selected=tool_selected,
            rule_id=rule_id,
            decision_summary=summary,
            evidence_ids=evidence_ids or [],
            plan_version=self.plan_version,
        )
        self.decision_history.append(record)
        
        self.current_agent_state = new_state
        self.state_version += 1
        self.updated_at = now_iso
