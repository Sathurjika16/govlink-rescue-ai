"""
GovLink Rescue AI - Dynamic Replanning Engine
Team TriNex | InnovaX Agentic AI Competition

Adjusts citizen recovery plans in response to real-world state changes:
- Task blocked (e.g. bank phone line unreachable) -> injects safe alternative channels.
- New sensitive exposure discovered (e.g. OTP shared) -> escalates urgency and injects emergency tasks.
- Financial loss observed -> injects formal dispute and police complaint procedures.
- Strictly preserves completed tasks (idempotent, no infinite replanning loops).
"""
import logging
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Set

from app.schemas.recovery import (
    RecoveryTask,
    TaskStatus,
    RecoveryUrgency,
    ExposureCategory,
    ExposureSeverity,
)
from app.agent.state import AgentSessionState
from app.agent.exposure_assessor import ExposureAssessor
from app.agent.planner import RecoveryPlanner

logger = logging.getLogger("govlink.replanner")


class RecoveryReplanner:
    """
    Executes dynamic replanning when citizen feedback or incident conditions change.
    """

    MAX_REPLAN_COUNT = 10

    @classmethod
    def handle_feedback(
        cls,
        state: AgentSessionState,
        task_id: str,
        new_status: str,
        feedback_reason: Optional[str] = None,
        new_exposures: Optional[List[str]] = None,
        new_financial_loss: Optional[bool] = None,
        transaction_type: Optional[str] = None,
    ) -> bool:
        """
        Evaluates task feedback and determines whether replanning is required.
        Returns True if plan was updated, False if no plan changes occurred.
        """
        if state.replan_count >= cls.MAX_REPLAN_COUNT:
            logger.warning("Session %s reached maximum replan count (%d)", state.session_id, cls.MAX_REPLAN_COUNT)
            return False

        now_iso = datetime.now(timezone.utc).isoformat()
        plan_changed = False
        replan_reasons: List[str] = []

        # Find target task
        target_task: Optional[RecoveryTask] = None
        for t in state.recovery_tasks:
            if t.task_id == task_id:
                target_task = t
                break

        # -------------------------------------------------------------
        # 1. Update Target Task Status
        # -------------------------------------------------------------
        if target_task:
            if new_status == "COMPLETED":
                if target_task.status != TaskStatus.COMPLETED:
                    target_task.status = TaskStatus.COMPLETED
                    target_task.updated_at = now_iso
                    if task_id not in state.completed_task_ids:
                        state.completed_task_ids.append(task_id)
                    if task_id in state.blocked_task_ids:
                        state.blocked_task_ids.remove(task_id)

            elif new_status == "BLOCKED":
                if target_task.status != TaskStatus.BLOCKED:
                    target_task.status = TaskStatus.BLOCKED
                    target_task.updated_at = now_iso
                    if task_id not in state.blocked_task_ids:
                        state.blocked_task_ids.append(task_id)

                    # Trigger alternative action selection
                    alt_task = RecoveryPlanner.select_alternative_action(task_id)
                    if alt_task:
                        # Check if already in plan
                        existing_ids = {t.task_id for t in state.recovery_tasks}
                        if alt_task.task_id not in existing_ids:
                            # Insert immediately after blocked task
                            idx = state.recovery_tasks.index(target_task)
                            state.recovery_tasks.insert(idx + 1, alt_task)
                            plan_changed = True
                            replan_reasons.append(
                                f"Task '{target_task.task_title}' was blocked ({feedback_reason or 'unreachable'}). "
                                f"Injected alternative action '{alt_task.task_title}'."
                            )
                    else:
                        # Generic safe fallback for financial containment
                        if "bank" in target_task.task_title.lower() or "card" in target_task.task_title.lower():
                            generic_alt_id = f"{task_id}-ALT-BRANCH"
                            existing_ids = {t.task_id for t in state.recovery_tasks}
                            if generic_alt_id not in existing_ids:
                                generic_alt = RecoveryTask(
                                    task_id=generic_alt_id,
                                    task_title="Emergency In-Person Visit to Nearest Bank Branch",
                                    task_description=(
                                        "Because phone hotlines are unreachable, proceed immediately to the nearest "
                                        "physical branch of your commercial bank with your National Identity Card and passbook "
                                        "to request an urgent manual debit freeze on your accounts."
                                    ),
                                    category="financial_containment",
                                    priority=1,
                                    urgency=RecoveryUrgency.IMMEDIATE,
                                    reason="Provides verified physical containment when call center lines are engaged.",
                                    status=TaskStatus.PENDING,
                                    dependency_ids=[],
                                    evidence_ids=["EVID-GOVPAY-002"],
                                    official_contact_reference=None,
                                    requires_user_confirmation=True,
                                    alternative_action_ids=[],
                                    created_at=now_iso,
                                    updated_at=now_iso,
                                )
                                idx = state.recovery_tasks.index(target_task)
                                state.recovery_tasks.insert(idx + 1, generic_alt)
                                plan_changed = True
                                replan_reasons.append(
                                    f"Task '{target_task.task_title}' was blocked. Injected in-person branch alternative."
                                )

            elif new_status == "FAILED":
                target_task.status = TaskStatus.FAILED
                target_task.updated_at = now_iso

            elif new_status == "NOT_APPLICABLE":
                target_task.status = TaskStatus.NOT_APPLICABLE
                target_task.updated_at = now_iso

            elif new_status == "IN_PROGRESS":
                target_task.status = TaskStatus.IN_PROGRESS
                target_task.updated_at = now_iso

        # -------------------------------------------------------------
        # 2. Check Newly Discovered Exposure Categories
        # -------------------------------------------------------------
        if new_exposures:
            current_categories = set(state.exposure_categories)
            clean_new = [e.lower() for e in new_exposures if e.lower() not in current_categories]
            if clean_new:
                state.exposure_categories.extend(clean_new)
                
                # Re-assess exposure severity and urgency
                updated_assessment = ExposureAssessor.assess(
                    exposure_categories=state.exposure_categories,
                    incident_timing=state.incident_context.get("incident_timing", "unknown"),
                    opened_link=state.incident_context.get("opened_message_or_link", True),
                    submitted_information=True,
                    made_payment=state.incident_context.get("made_payment", False),
                    observed_unauthorized=state.incident_context.get("observed_unauthorized_activity", False),
                )
                state.exposure_assessment = updated_assessment

                # Regenerate plan, preserving completed tasks
                new_plan = RecoveryPlanner.generate_plan(
                    assessment=updated_assessment,
                    incident_context=state.incident_context,
                    existing_tasks=state.recovery_tasks,
                    bank_name=state.incident_context.get("bank_name"),
                )
                state.recovery_tasks = new_plan
                plan_changed = True
                replan_reasons.append(
                    f"New exposure categories reported: {', '.join(clean_new)}. "
                    f"Re-assessed exposure severity to '{updated_assessment.exposure_severity.value}' "
                    f"and urgency to '{updated_assessment.recovery_urgency.value}'."
                )

        # -------------------------------------------------------------
        # 3. Check Newly Discovered Financial Loss
        # -------------------------------------------------------------
        if new_financial_loss is True:
            if transaction_type:
                state.incident_context["transaction_type"] = transaction_type
            if not state.incident_context.get("observed_unauthorized_activity"):
                state.incident_context["observed_unauthorized_activity"] = True
                if ExposureCategory.OBSERVED_UNAUTHORIZED_TRANSACTIONS.value not in state.exposure_categories:
                    state.exposure_categories.append(ExposureCategory.OBSERVED_UNAUTHORIZED_TRANSACTIONS.value)

                updated_assessment = ExposureAssessor.assess(
                    exposure_categories=state.exposure_categories,
                    incident_timing=state.incident_context.get("incident_timing", "unknown"),
                    opened_link=True,
                    submitted_information=True,
                    made_payment=True,
                    observed_unauthorized=True,
                    transaction_type=state.incident_context.get("transaction_type", "unknown"),
                )
                state.exposure_assessment = updated_assessment

                new_plan = RecoveryPlanner.generate_plan(
                    assessment=updated_assessment,
                    incident_context=state.incident_context,
                    existing_tasks=state.recovery_tasks,
                    bank_name=state.incident_context.get("bank_name"),
                )
                state.recovery_tasks = new_plan
                plan_changed = True
                replan_reasons.append(
                    "Unauthorized financial loss reported. Escalated recovery urgency to IMMEDIATE "
                    "and injected bank transaction dispute and police reporting procedures."
                )

        # -------------------------------------------------------------
        # 4. Finalize Replan State
        # -------------------------------------------------------------
        if plan_changed:
            state.plan_version += 1
            state.replan_count += 1
            state.replan_reason = " | ".join(replan_reasons)
            state.updated_at = now_iso

        return plan_changed
