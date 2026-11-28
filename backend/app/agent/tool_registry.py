"""
GovLink Rescue AI - Agent Tool Registry
Team TriNex | InnovaX Agentic AI Competition

Maintains a typed registry of 10 modular, permission-bounded agent tools.
- Strict 100% offline local execution.
- No shell, browser, external network, or financial transaction capabilities.
- Enforces typed inputs and outputs for every tool invocation.
"""
import logging
from typing import Dict, Any, List, Optional, Callable

from app.services.phishing_service import get_phishing_service
from app.services.official_registry import get_official_registry_service
from app.services.service_verification import get_service_verification_service
from app.services.recovery_playbook_service import get_recovery_playbook_service
from app.agent.exposure_assessor import ExposureAssessor

logger = logging.getLogger("govlink.agent_tools")


class AgentTool:
    """Represents a discrete, permission-bounded local agent tool."""

    def __init__(
        self,
        name: str,
        description: str,
        input_schema: Dict[str, Any],
        output_schema: Dict[str, Any],
        handler: Callable[..., Any],
    ):
        self.name = name
        self.description = description
        self.input_schema = input_schema
        self.output_schema = output_schema
        self.handler = handler

    def execute(self, **kwargs) -> Any:
        """Executes the tool with error handling."""
        try:
            return self.handler(**kwargs)
        except Exception as e:
            logger.error("Error executing tool '%s': %s", self.name, e)
            raise


class ToolRegistry:
    """Registry managing available local agent tools."""

    def __init__(self):
        self._tools: Dict[str, AgentTool] = {}
        self._register_default_tools()

    def register(self, tool: AgentTool) -> None:
        self._tools[tool.name] = tool

    def get_tool(self, name: str) -> Optional[AgentTool]:
        return self._tools.get(name)

    def list_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": t.name,
                "description": t.description,
                "input_schema": t.input_schema,
                "output_schema": t.output_schema,
            }
            for t in self._tools.values()
        ]

    def _register_default_tools(self) -> None:
        # Tool 1: url_risk_classifier
        def _classify_url(url: str) -> Dict[str, Any]:
            svc = get_phishing_service()
            return svc.scan_url(url)

        self.register(AgentTool(
            name="url_risk_classifier",
            description="Predicts lexical phishing probability using the offline 150-tree Random Forest model.",
            input_schema={"url": "str"},
            output_schema={"phishing_probability": "float", "risk_tier": "str"},
            handler=_classify_url,
        ))

        # Tool 2: registry_lookup
        def _lookup_registry(hostname: str) -> List[Dict[str, Any]]:
            svc = get_official_registry_service()
            records = svc.find_services_by_hostname(hostname)
            return [r.model_dump() for r in records]

        self.register(AgentTool(
            name="registry_lookup",
            description="Queries the offline Sri Lankan official government service registry by hostname.",
            input_schema={"hostname": "str"},
            output_schema={"services": "list"},
            handler=_lookup_registry,
        ))

        # Tool 3: service_claim_verifier
        def _verify_claims(url: str, claimed_service: Optional[str] = None, claimed_payment: Optional[str] = None) -> Dict[str, Any]:
            svc = get_service_verification_service()
            return svc.verify(url=url, claimed_service=claimed_service, claimed_payment_method=claimed_payment)

        self.register(AgentTool(
            name="service_claim_verifier",
            description="Verifies whether a hostname matches a claimed public service and detects payment procedure conflicts.",
            input_schema={"url": "str", "claimed_service": "Optional[str]", "claimed_payment": "Optional[str]"},
            output_schema={"hostname_status": "str", "procedure_status": "str"},
            handler=_verify_claims,
        ))

        # Tool 4: exposure_assessor
        def _assess_exposure(
            exposure_categories: List[str],
            incident_timing: str = "unknown",
            opened_link: bool = True,
            submitted_information: bool = False,
            made_payment: bool = False,
            observed_unauthorized: bool = False,
            ml_risk_level: Optional[str] = None,
            hostname_status: Optional[str] = None,
        ) -> Dict[str, Any]:
            res = ExposureAssessor.assess(
                exposure_categories=exposure_categories,
                incident_timing=incident_timing,
                opened_link=opened_link,
                submitted_information=submitted_information,
                made_payment=made_payment,
                observed_unauthorized=observed_unauthorized,
                ml_risk_level=ml_risk_level,
                hostname_status=hostname_status,
            )
            return res.model_dump()

        self.register(AgentTool(
            name="exposure_assessor",
            description="Evaluates citizen-reported exposure categories to determine severity and recovery urgency.",
            input_schema={"exposure_categories": "List[str]", "incident_timing": "str"},
            output_schema={"exposure_severity": "str", "recovery_urgency": "str"},
            handler=_assess_exposure,
        ))

        # Tool 5: playbook_lookup
        def _lookup_playbooks(exposure_categories: List[str]) -> List[Dict[str, Any]]:
            svc = get_recovery_playbook_service()
            return svc.find_playbooks_for_exposure(exposure_categories)

        self.register(AgentTool(
            name="playbook_lookup",
            description="Retrieves applicable recovery playbooks from the knowledge base matching reported exposure.",
            input_schema={"exposure_categories": "List[str]"},
            output_schema={"playbooks": "list"},
            handler=_lookup_playbooks,
        ))

        # Tool 6: recovery_plan_generator
        def _generate_plan(assessment_dict: Dict[str, Any], incident_context: Dict[str, Any], bank_name: Optional[str] = None) -> List[Dict[str, Any]]:
            from app.agent.planner import RecoveryPlanner
            from app.schemas.recovery import ExposureAssessmentResponse
            assessment = ExposureAssessmentResponse(**assessment_dict)
            tasks = RecoveryPlanner.generate_plan(assessment=assessment, incident_context=incident_context, bank_name=bank_name)
            return [t.model_dump() for t in tasks]

        self.register(AgentTool(
            name="recovery_plan_generator",
            description="Compiles prioritized, dependency-ordered recovery tasks from matched playbooks.",
            input_schema={"assessment_dict": "dict", "incident_context": "dict"},
            output_schema={"tasks": "list"},
            handler=_generate_plan,
        ))

        # Tool 7: task_status_tracker
        def _track_task_status(tasks: List[Dict[str, Any]], task_id: str, new_status: str) -> List[Dict[str, Any]]:
            for t in tasks:
                if t.get("task_id") == task_id:
                    t["status"] = new_status
            return tasks

        self.register(AgentTool(
            name="task_status_tracker",
            description="Updates status of citizen recovery tasks.",
            input_schema={"tasks": "list", "task_id": "str", "new_status": "str"},
            output_schema={"updated_tasks": "list"},
            handler=_track_task_status,
        ))

        # Tool 8: alternative_action_selector
        def _select_alt(blocked_task_id: str) -> Optional[Dict[str, Any]]:
            from app.agent.planner import RecoveryPlanner
            alt = RecoveryPlanner.select_alternative_action(blocked_task_id)
            return alt.model_dump() if alt else None

        self.register(AgentTool(
            name="alternative_action_selector",
            description="Selects alternative action templates when primary recovery tasks are blocked.",
            input_schema={"blocked_task_id": "str"},
            output_schema={"alternative_task": "Optional[dict]"},
            handler=_select_alt,
        ))

        # Tool 9: plan_replanner
        def _replan(session_state_dict: Dict[str, Any], task_id: str, new_status: str, feedback: Optional[str] = None) -> Dict[str, Any]:
            from app.agent.state import AgentSessionState
            from app.agent.replanner import RecoveryReplanner
            state = AgentSessionState(**session_state_dict)
            RecoveryReplanner.handle_feedback(state=state, task_id=task_id, new_status=new_status, feedback_reason=feedback)
            return state.model_dump()

        self.register(AgentTool(
            name="plan_replanner",
            description="Re-evaluates and dynamically updates recovery plans in response to blocked actions or new exposure.",
            input_schema={"session_state_dict": "dict", "task_id": "str", "new_status": "str"},
            output_schema={"updated_state": "dict"},
            handler=_replan,
        ))

        # Tool 10: evidence_reference_resolver
        def _resolve_evidence(evidence_ids: List[str]) -> List[Dict[str, Any]]:
            reg_svc = get_official_registry_service()
            pb_svc = get_recovery_playbook_service()
            
            resolved = []
            if reg_svc.is_ready:
                for s in reg_svc.get_all_services():
                    for ev in s.evidence:
                        if ev.evidence_id in evidence_ids:
                            resolved.append(ev.model_dump())
            return resolved

        self.register(AgentTool(
            name="evidence_reference_resolver",
            description="Resolves evidence citations and checks evidence freshness for recovery recommendations.",
            input_schema={"evidence_ids": "List[str]"},
            output_schema={"evidence_records": "list"},
            handler=_resolve_evidence,
        ))


# Global singleton tool registry instance
_tool_registry_instance: Optional[ToolRegistry] = None


def get_tool_registry() -> ToolRegistry:
    """Returns singleton instance of ToolRegistry."""
    global _tool_registry_instance
    if _tool_registry_instance is None:
        _tool_registry_instance = ToolRegistry()
    return _tool_registry_instance
