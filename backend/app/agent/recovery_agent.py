"""
GovLink Rescue AI - Central Agent Orchestrator
Team TriNex | InnovaX Agentic AI Competition

Orchestrates the Perceive -> Decide -> Plan -> Act -> Observe -> Replan loop.
- Manages agent lifecycle and state transitions.
- Dispatches modular tools and generates prioritized recovery plans.
- Tracks citizen feedback and triggers dynamic replanning.
- Produces a transparent, structured decision trace for competition demonstration.
"""
import logging
from typing import Dict, List, Optional, Any

from app.schemas.recovery import (
    AgentStateEnum,
    SessionCreateRequest,
    ExposureAssessmentRequest,
    TaskFeedbackRequest,
    TaskStatus,
)
from app.agent.state import AgentSessionState
from app.agent.tool_registry import get_tool_registry
from app.agent.exposure_assessor import ExposureAssessor
from app.agent.planner import RecoveryPlanner
from app.agent.replanner import RecoveryReplanner

logger = logging.getLogger("govlink.recovery_agent")


class RecoveryAgent:
    """
    Goal-oriented, stateful recovery agent orchestrating citizen incident remediation.
    """

    def __init__(self):
        self.tool_registry = get_tool_registry()

    def initialize_session(self, request: SessionCreateRequest) -> AgentSessionState:
        """
        Creates and initializes a new recovery session.
        Evaluates optional URL context and transitions to COLLECTING_INFORMATION.
        """
        state = AgentSessionState()
        
        # Store initial context
        state.incident_context = {
            "url": request.url,
            "claimed_service": request.claimed_service,
            "communication_channel": request.communication_channel.value,
            "incident_timing": request.incident_timing.value,
            "opened_message_or_link": request.opened_message_or_link,
            "initial_notes": getattr(request, "initial_notes", None),
        }

        # If a URL was supplied, perceive ML risk and registry status
        if request.url:
            try:
                url_tool = self.tool_registry.get_tool("url_risk_classifier")
                if url_tool:
                    state.ml_assessment = url_tool.execute(url=request.url)

                claim_tool = self.tool_registry.get_tool("service_claim_verifier")
                if claim_tool:
                    state.official_verification = claim_tool.execute(
                        url=request.url,
                        claimed_service=request.claimed_service,
                    )
            except Exception as e:
                logger.error("Error evaluating initial URL context: %s", e)

        # Transition INITIALIZED -> COLLECTING_INFORMATION
        state.transition_to(
            new_state=AgentStateEnum.COLLECTING_INFORMATION,
            triggering_event="START_SESSION",
            tool_selected="initialize_session",
            rule_id="RULE-INIT-START",
            summary=(
                f"Initialized incident intake session. Channel: {request.communication_channel.value}, "
                f"Timing: {request.incident_timing.value}, URL provided: {bool(request.url)}."
            ),
        )

        return state

    def assess_incident(
        self,
        state: AgentSessionState,
        request: ExposureAssessmentRequest,
    ) -> AgentSessionState:
        """
        Perceives exposure questionnaire answers, computes severity and urgency,
        compiles prioritized recovery tasks, and transitions to AWAITING_USER_ACTION.
        """
        # Update incident context
        tx_type_str = request.transaction_type.value if hasattr(request.transaction_type, "value") else str(request.transaction_type or "unknown")
        state.incident_context.update({
            "opened_message_or_link": request.opened_message_or_link,
            "submitted_information": request.submitted_information,
            "made_payment": request.made_payment,
            "downloaded_app": request.downloaded_app,
            "observed_unauthorized_activity": request.observed_unauthorized_activity,
            "transaction_type": tx_type_str,
            "bank_name": request.bank_name,
        })
        state.exposure_categories = [c.value for c in request.exposure_categories]

        # 1. Transition COLLECTING_INFORMATION -> ASSESSING_EXPOSURE
        state.transition_to(
            new_state=AgentStateEnum.ASSESSING_EXPOSURE,
            triggering_event="SUBMIT_EXPOSURE_ANSWERS",
            tool_selected="exposure_assessor",
            rule_id="RULE-TRANS-ASSESS",
            summary=f"Citizen reported {len(state.exposure_categories)} exposure categories.",
        )

        # Execute Exposure Assessor
        ml_tier = state.ml_assessment.get("risk_level") if state.ml_assessment else None
        host_status = state.official_verification.get("hostname_status") if state.official_verification else None

        assessment = ExposureAssessor.assess(
            exposure_categories=state.exposure_categories,
            incident_timing=state.incident_context.get("incident_timing", "unknown"),
            opened_link=request.opened_message_or_link,
            submitted_information=request.submitted_information,
            made_payment=request.made_payment,
            observed_unauthorized=request.observed_unauthorized_activity,
            ml_risk_level=ml_tier,
            hostname_status=host_status,
            transaction_type=tx_type_str,
        )
        state.exposure_assessment = assessment

        # 2. Transition ASSESSING_EXPOSURE -> GENERATING_PLAN
        state.transition_to(
            new_state=AgentStateEnum.GENERATING_PLAN,
            triggering_event="EXPOSURE_EVALUATED",
            tool_selected="recovery_plan_generator",
            rule_id="RULE-TRANS-GEN-PLAN",
            summary=(
                f"Evaluated exposure severity as '{assessment.exposure_severity.value}' "
                f"and recovery urgency as '{assessment.recovery_urgency.value}'."
            ),
        )

        # Execute Recovery Planner
        tasks = RecoveryPlanner.generate_plan(
            assessment=assessment,
            incident_context=state.incident_context,
            existing_tasks=state.recovery_tasks,
            bank_name=request.bank_name,
        )
        state.recovery_tasks = tasks

        # 3. Transition GENERATING_PLAN -> AWAITING_USER_ACTION
        state.transition_to(
            new_state=AgentStateEnum.AWAITING_USER_ACTION,
            triggering_event="PLAN_COMPILED",
            tool_selected="present_plan",
            rule_id="RULE-TRANS-AWAIT-ACTION",
            summary=f"Generated {len(tasks)} prioritized recovery tasks for citizen action.",
        )

        return state

    def process_feedback(
        self,
        state: AgentSessionState,
        request: TaskFeedbackRequest,
    ) -> AgentSessionState:
        """
        Receives citizen task feedback, triggers dynamic replanning when conditions change,
        and updates the recovery plan version and state.
        """
        clean_new_exposures = [c.value for c in request.new_exposures] if request.new_exposures else None

        # Check if replanning trigger conditions exist
        triggers_replan = (
            request.status in ("BLOCKED", "FAILED")
            or bool(clean_new_exposures)
            or bool(request.new_financial_loss_reported)
        )

        if triggers_replan:
            # Transition AWAITING_USER_ACTION -> REPLANNING
            state.transition_to(
                new_state=AgentStateEnum.REPLANNING,
                triggering_event=f"FEEDBACK_{request.status}",
                tool_selected="plan_replanner",
                rule_id="RULE-REPLAN-TRIGGERED",
                summary=(
                    f"Replanning triggered for task '{request.task_id}' (Status: {request.status}). "
                    f"Reason: {request.feedback_reason or 'No reason provided'}."
                ),
            )

            # Execute replanner
            tx_type_str = request.transaction_type.value if hasattr(request.transaction_type, "value") else (str(request.transaction_type) if request.transaction_type else None)
            plan_updated = RecoveryReplanner.handle_feedback(
                state=state,
                task_id=request.task_id,
                new_status=request.status,
                feedback_reason=request.feedback_reason,
                new_exposures=clean_new_exposures,
                new_financial_loss=request.new_financial_loss_reported,
                transaction_type=tx_type_str,
            )

            # Transition REPLANNING -> AWAITING_USER_ACTION
            state.transition_to(
                new_state=AgentStateEnum.AWAITING_USER_ACTION,
                triggering_event="REPLANNING_COMPLETED",
                tool_selected="present_updated_plan",
                rule_id="RULE-REPLAN-EMITTED",
                summary=(
                    f"Replanning completed (Plan v{state.plan_version}). "
                    f"Total active recovery tasks: {len(state.recovery_tasks)}."
                ),
            )
        else:
            # Normal completion update without replanning
            RecoveryReplanner.handle_feedback(
                state=state,
                task_id=request.task_id,
                new_status=request.status,
                feedback_reason=request.feedback_reason,
            )

        # Check if all required recovery tasks are completed
        pending_or_in_progress = [
            t for t in state.recovery_tasks
            if t.status in (TaskStatus.PENDING, TaskStatus.IN_PROGRESS)
        ]
        if not pending_or_in_progress and state.recovery_tasks:
            if state.current_agent_state != AgentStateEnum.RECOVERY_TASKS_COMPLETED:
                state.transition_to(
                    new_state=AgentStateEnum.RECOVERY_TASKS_COMPLETED,
                    triggering_event="ALL_TASKS_CONFIRMED",
                    tool_selected="completion_checker",
                    rule_id="RULE-RECOVERY-COMPLETED",
                    summary="All scheduled recovery actions have been completed by the citizen.",
                )

        return state


# Global singleton agent instance
_recovery_agent_instance: Optional[RecoveryAgent] = None


def get_recovery_agent() -> RecoveryAgent:
    """Returns singleton instance of RecoveryAgent."""
    global _recovery_agent_instance
    if _recovery_agent_instance is None:
        _recovery_agent_instance = RecoveryAgent()
    return _recovery_agent_instance
