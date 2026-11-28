# GovLink Rescue AI – Agent Architecture & State Machine Specification

**Team:** TriNex | InnovaX Agentic AI Competition  
**Module:** Agent Core (`backend/app/agent/`)  
**Status:** Implemented & Verified  

---

## 1. Architectural Philosophy

The GovLink Rescue AI Recovery Agent is designed to provide **deterministic, explainable, and privacy-preserving recovery assistance** to Sri Lankan citizens after potential cyber scam or phishing exposure.

Unlike unconstrained, generative LLM agents that may hallucinate critical financial instructions or invent non-existent phone numbers, GovLink Rescue AI uses:
1. **Deterministic State Transitions:** An explicit Finite State Machine (FSM) where each transition requires a valid triggering event, tool invocation, and rule ID.
2. **Deterministic Playbook Selection:** 12 evidence-backed recovery playbooks authored directly from authoritative Sri Lankan regulatory sources (Sri Lanka CERT, CBSL, Sri Lanka Police CID Cyber Crime Division).
3. **Structured Audit Traces:** Every decision is permanently recorded in the session's `decision_history` array with timestamps, triggering events, and rationale.
4. **Human-in-the-Loop Governance:** The agent never autonomously executes banking transactions, freezes citizen accounts, or lodges legal complaints without explicit user confirmation.

---

## 2. Agent State Machine Specification

The agent operates across 9 well-defined states:

```mermaid
stateDiagram-v2
    [*] --> INITIALIZED: Session Created
    INITIALIZED --> COLLECTING_INFORMATION: Intake Initiated
    COLLECTING_INFORMATION --> ASSESSING_EXPOSURE: Questionnaire Submitted
    ASSESSING_EXPOSURE --> GENERATING_PLAN: Assessment Complete
    ASSESSING_EXPOSURE --> COLLECTING_INFORMATION: Missing Information
    GENERATING_PLAN --> AWAITING_USER_ACTION: Plan Rendered to Citizen
    AWAITING_USER_ACTION --> REPLANNING: Task Blocked / New Loss / New OTP
    REPLANNING --> AWAITING_USER_ACTION: Plan Updated (Version Incremented)
    AWAITING_USER_ACTION --> RECOVERY_TASKS_COMPLETED: All Tasks Confirmed Done
    RECOVERY_TASKS_COMPLETED --> FOLLOW_UP_REQUIRED: Monitoring Guidance
    INITIALIZED --> ERROR: Malformed Input
    AWAITING_USER_ACTION --> ERROR: Unrecoverable Fault
    ERROR --> INITIALIZED: Session Reset
```

### Valid Transition Table:

| Current State | Permitted Target States | Triggering Event | Tool / Rule Identifier |
| :--- | :--- | :--- | :--- |
| `INITIALIZED` | `COLLECTING_INFORMATION`, `ERROR` | `START_SESSION` | `RULE-INIT-START` |
| `COLLECTING_INFORMATION` | `ASSESSING_EXPOSURE`, `ERROR` | `SUBMIT_ANSWERS` | `RULE-ASSESS-EVAL` |
| `ASSESSING_EXPOSURE` | `GENERATING_PLAN`, `COLLECTING_INFORMATION`, `ERROR` | `GENERATE_PLAN` | `RULE-PLAN-GEN` |
| `GENERATING_PLAN` | `AWAITING_USER_ACTION`, `ERROR` | `RENDER_PLAN` | `RULE-RENDER-TASKS` |
| `AWAITING_USER_ACTION` | `REPLANNING`, `RECOVERY_TASKS_COMPLETED`, `ERROR` | `TASK_FEEDBACK` | `RULE-TASK-UPDATE` |
| `REPLANNING` | `AWAITING_USER_ACTION`, `ERROR` | `EMIT_NEW_PLAN` | `RULE-REPLAN-MUTATE` |
| `RECOVERY_TASKS_COMPLETED` | `FOLLOW_UP_REQUIRED`, `AWAITING_USER_ACTION` | `COMPLETE_RECOVERY` | `RULE-FINISH-ADVISE` |
| `FOLLOW_UP_REQUIRED` | `AWAITING_USER_ACTION`, `INITIALIZED` | `REOPEN_SESSION` | `RULE-REOPEN` |
| `ERROR` | `INITIALIZED` | `RESET_SESSION` | `RULE-RESET-FAILSAFE` |

---

## 3. Tool Registry & Strict Offline Boundary

The agent leverages **10 modular local tools** managed by `ToolRegistry` (`backend/app/agent/tool_registry.py`). Every tool executes in-process and is completely disconnected from external internet sockets:

| Tool Name | Input Schema | Output Schema | Underlying Engine / Service |
| :--- | :--- | :--- | :--- |
| `url_risk_classifier` | `{"url": "str"}` | `{"phishing_probability": "float", "risk_tier": "str"}` | 150-tree Random Forest (`PhishingPredictionService`) |
| `registry_lookup` | `{"hostname": "str"}` | `{"services": "list"}` | Verified Government Registry (`OfficialRegistryService`) |
| `service_claim_verifier`| `{"url": "str", "claimed_service": "str"}` | `{"hostname_status": "str", "procedure_status": "str"}` | Procedure Verifier (`ServiceVerificationService`) |
| `exposure_assessor` | `{"exposure_categories": "list"}` | `{"exposure_severity": "str", "recovery_urgency": "str"}` | Deterministic Assessor (`ExposureAssessor`) |
| `playbook_lookup` | `{"exposure_categories": "list"}` | `{"playbooks": "list"}` | Playbook Indexer (`RecoveryPlaybookService`) |
| `recovery_plan_generator`| `{"assessment": "dict", "context": "dict"}` | `{"tasks": "list"}` | Topological Planner (`RecoveryPlanner`) |
| `alternative_action_selector` | `{"task_id": "str"}` | `{"alternative_task": "dict"}` | Fallback Selector (`RecoveryPlanner`) |
| `bank_contact_resolver`| `{"bank_name": "str"}` | `{"hotline": "str", "portal": "str"}` | Sri Lankan Bank Registry Resolver |
| `plan_reviser` | `{"session_id": "str", "feedback": "dict"}` | `{"plan_version": "int", "tasks": "list"}` | Dynamic Replanner (`RecoveryReplanner`) |
| `session_exporter` | `{"session_id": "str"}` | `{"summary": "dict"}` | Audit Log Exporter |

---

## 4. Dynamic Replanning Mechanics

When a citizen interacts with the recovery plan, real-world obstacles often arise:
- The bank's 24/7 card center phone line is busy or engaged.
- The citizen discovers new fraudulent transactions after initial assessment.
- The citizen remembers they also entered an OTP or PIN.

The `RecoveryReplanner` (`backend/app/agent/replanner.py`) resolves these dynamically:

```mermaid
sequenceDiagram
    autonumber
    actor Citizen
    participant UI as React Recovery UI
    participant API as FastAPI Router
    participant Agent as RecoveryAgent
    participant Replanner as RecoveryReplanner
    participant Planner as RecoveryPlanner

    Citizen->>UI: Clicks "Report Blocked" on Hotline Task
    UI->>API: POST /sessions/{id}/feedback {task_id, status: "BLOCKED"}
    API->>Agent: handle_task_feedback()
    Agent->>Replanner: handle_feedback(task_id, "BLOCKED")
    Replanner->>Planner: select_alternative_action(task_id)
    Planner-->>Replanner: ACT-CRD-ALT-APP ("In-App Temporary Card Lock")
    Replanner->>Replanner: Injects ACT-CRD-ALT-APP immediately after blocked task
    Replanner->>Replanner: Increment plan_version (v1 -> v2)
    Replanner-->>Agent: Plan Mutated (True)
    Agent-->>API: Updated AgentSessionResponse
    API-->>UI: 200 OK (Render Replan Banner + In-App Lock Task)
    UI-->>Citizen: Displays Alternative Action
```

### Safety Guards in Replanning:
1. **Preservation of Completed Work:** Previously completed tasks are never reset to pending when a plan is updated.
2. **Preservation of Blocked Records:** Blocked tasks remain marked as `BLOCKED` for historical auditing and bank dispute evidence.
3. **Replan Cap:** Maximum of 5 replanning iterations per session (`MAX_REPLAN_COUNT = 5`) to prevent thrashing loops.
4. **Non-Downgrading Urgency:** If financial loss is newly reported, urgency escalates to `IMMEDIATE` and cannot be lowered by subsequent non-critical updates.
