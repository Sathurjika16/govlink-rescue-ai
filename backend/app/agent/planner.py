"""
GovLink Rescue AI - Recovery Plan Generator
Team TriNex | InnovaX Agentic AI Competition

Compiles triggered recovery playbooks into prioritized, actionable, dependency-aware recovery tasks.
- Resolves task dependencies.
- Deduplicates overlapping actions across playbooks.
- Customizes contact channels using official registry data and citizen's bank name.
- Strictly marks all tasks as requiring explicit citizen confirmation.
"""
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Set

from app.schemas.recovery import (
    RecoveryTask,
    TaskStatus,
    RecoveryUrgency,
    ExposureAssessmentResponse,
)
from app.services.recovery_playbook_service import get_recovery_playbook_service
from app.services.official_registry import get_official_registry_service


class RecoveryPlanner:
    """
    Generates prioritized, dependency-ordered recovery plans.
    """

    @classmethod
    def generate_plan(
        cls,
        assessment: ExposureAssessmentResponse,
        incident_context: Dict[str, Any],
        existing_tasks: Optional[List[RecoveryTask]] = None,
        bank_name: Optional[str] = None,
    ) -> List[RecoveryTask]:
        """
        Compiles actionable recovery tasks for citizen guidance.
        """
        pb_service = get_recovery_playbook_service()
        reg_service = get_official_registry_service()
        
        # 1. Fetch matching playbooks
        matched_playbooks = pb_service.find_playbooks_for_exposure(assessment.exposure_categories)
        
        # If no specific playbook matched or category is empty, default to prevention/unknown
        if not matched_playbooks:
            if "received_message_only" in assessment.exposure_categories:
                matched_playbooks = [pb_service.get_playbook_by_id("PLAYBOOK-01-MSG-PREVENTION")]
            else:
                matched_playbooks = [pb_service.get_playbook_by_id("PLAYBOOK-11-UNKNOWN-EXPOSURE")]

        matched_playbooks = [pb for pb in matched_playbooks if pb is not None]

        # 2. Extract action templates and deduplicate by template_id
        now_iso = datetime.now(timezone.utc).isoformat()
        raw_tasks: Dict[str, RecoveryTask] = {}
        
        # Preserve previously completed, blocked, or alternative tasks if supplied
        existing_status_map: Dict[str, TaskStatus] = {}
        preserved_extra_tasks: List[RecoveryTask] = []
        if existing_tasks:
            for t in existing_tasks:
                existing_status_map[t.task_id] = t.status
                if "ALT" in t.task_id or t.status == TaskStatus.BLOCKED:
                    preserved_extra_tasks.append(t)

        for pb in matched_playbooks:
            for act in pb.get("action_templates", []):
                tid = act["template_id"]
                if tid in raw_tasks:
                    continue  # Deduplicated

                # Customize description with bank name if available
                desc = act["description"]
                title = act["title"]
                if bank_name:
                    if "bank" in title.lower():
                        title = f"{title} ({bank_name})"
                    if "bank" in desc.lower():
                        desc = desc.replace("your bank's", f"{bank_name}'s").replace("your issuing bank's", f"{bank_name}'s")

                # Transaction-type tailoring for dispute actions
                tx_type = (incident_context.get("transaction_type") or "").lower()
                if tid == "ACT-TX-01":
                    if tx_type in ("debit_card", "credit_card"):
                        title = f"Lodge Formal Card Fraud Dispute & Chargeback ({bank_name or 'Bank'})"
                        desc = (
                            "Contact your bank's card fraud dispute desk within 24 hours to formally record an unauthorized "
                            "card transaction dispute under Visa/Mastercard chargeback guidelines. Request a formal Complaint "
                            "Reference Number. Note: Transaction reversal or reimbursement is subject to bank fraud investigation "
                            "and cannot be guaranteed."
                        )
                    elif tx_type == "bank_transfer_cefts":
                        title = f"Request Urgent Interbank Recall via LankaPay CEFTS Protocol ({bank_name or 'Bank'})"
                        desc = (
                            "Immediately contact your bank's electronic funds operations desk to request an urgent interbank "
                            "recall through LankaPay. Because CEFTS transfers settle in real-time, stop-payments are only possible "
                            "before clearing. A formal police complaint entry is typically required by the beneficiary bank. "
                            "Note: Fund recovery is never guaranteed and depends on whether recipient funds remain available."
                        )
                    elif tx_type == "unknown":
                        desc += " Determine whether the deduction was a direct card charge or an account-to-account transfer."

                # Resolve official contact reference
                contact_ref = act.get("official_contact_reference")
                
                # If playbook provides evidence IDs, attach them
                ev_ids = pb.get("evidence_ids", [])

                task_urgency = RecoveryUrgency(act.get("urgency", "ROUTINE"))
                
                # Check status
                status = existing_status_map.get(tid, TaskStatus.PENDING)

                task = RecoveryTask(
                    task_id=tid,
                    task_title=title,
                    task_description=desc,
                    category=act.get("category", "remediation"),
                    priority=act.get("priority", 5),
                    urgency=task_urgency,
                    reason=act.get("reason", "Protective recovery action."),
                    status=status,
                    dependency_ids=act.get("dependency_template_ids", []),
                    evidence_ids=ev_ids,
                    official_contact_reference=contact_ref,
                    requires_user_confirmation=True,
                    alternative_action_ids=act.get("alternative_template_ids", []),
                    created_at=now_iso,
                    updated_at=now_iso,
                )
                raw_tasks[tid] = task

        # Preserve any active alternative tasks into raw_tasks
        for alt_t in preserved_extra_tasks:
            if alt_t.task_id not in raw_tasks:
                raw_tasks[alt_t.task_id] = alt_t

        # 3. Sort tasks by urgency and priority (IMMEDIATE -> URGENT -> ROUTINE; Priority 1 -> 5)
        urgency_weight = {
            RecoveryUrgency.IMMEDIATE: 1,
            RecoveryUrgency.URGENT: 2,
            RecoveryUrgency.ROUTINE: 3,
            RecoveryUrgency.INFORMATION_REQUIRED: 4,
        }

        tasks_list = list(raw_tasks.values())
        tasks_list.sort(key=lambda t: (urgency_weight.get(t.urgency, 5), t.priority))

        # 4. Dependency re-ordering (Ensure dependencies appear before dependent tasks)
        resolved_tasks: List[RecoveryTask] = []
        visited = set()

        def visit(task: RecoveryTask):
            if task.task_id in visited:
                return
            for dep_id in task.dependency_ids:
                if dep_id in raw_tasks and dep_id not in visited:
                    visit(raw_tasks[dep_id])
            visited.add(task.task_id)
            resolved_tasks.append(task)

        for t in tasks_list:
            visit(t)

        return resolved_tasks

    @classmethod
    def select_alternative_action(cls, blocked_task_id: str) -> Optional[RecoveryTask]:
        """
        Retrieves a designated alternative task template for a blocked task.
        """
        pb_service = get_recovery_playbook_service()
        now_iso = datetime.now(timezone.utc).isoformat()

        for pb in pb_service.get_all_playbooks():
            for alt in pb.get("alternative_actions", []):
                if alt.get("replaces_template_id") == blocked_task_id:
                    alt_id = alt.get("alternative_id", f"{blocked_task_id}-ALT")
                    return RecoveryTask(
                        task_id=alt_id,
                        task_title=alt.get("title", "Alternative Recovery Action"),
                        task_description=alt.get("description", ""),
                        category=alt.get("category", "financial_containment"),
                        priority=alt.get("priority", 1),
                        urgency=RecoveryUrgency.IMMEDIATE,
                        reason=alt.get("reason", "Designated alternative for blocked action."),
                        status=TaskStatus.PENDING,
                        dependency_ids=[],
                        evidence_ids=pb.get("evidence_ids", []),
                        official_contact_reference=None,
                        requires_user_confirmation=True,
                        alternative_action_ids=[],
                        created_at=now_iso,
                        updated_at=now_iso,
                    )
        return None
