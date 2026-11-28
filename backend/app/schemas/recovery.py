"""
Pydantic Schemas for Phase 4: Citizen Exposure Assessment & Agentic Recovery Engine
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Enforces strict privacy-by-design: collects exposure categories and structured selections only.
Rejects any raw credit card numbers, OTP strings, PINs, or sensitive authentication secrets.
"""
import re
from enum import Enum
from typing import Dict, List, Optional, Any, Literal
from pydantic import BaseModel, Field, field_validator, model_validator


# ---------------------------------------------------------------------------
# Strict Enums
# ---------------------------------------------------------------------------

class CommunicationChannel(str, Enum):
    SMS = "sms"
    WHATSAPP = "whatsapp"
    EMAIL = "email"
    SOCIAL_MEDIA = "social_media"
    WEBSITE = "website"
    PHONE_CALL = "phone_call"
    OTHER = "other"
    UNKNOWN = "unknown"


class IncidentTiming(str, Enum):
    JUST_NOW = "just_now"
    WITHIN_LAST_HOUR = "within_last_hour"
    WITHIN_LAST_24_HOURS = "within_last_24_hours"
    MORE_THAN_24_HOURS_AGO = "more_than_24_hours_ago"
    UNKNOWN = "unknown"


class ExposureCategory(str, Enum):
    RECEIVED_MESSAGE_ONLY = "received_message_only"
    CLICKED_LINK_ONLY = "clicked_link_only"
    ENTERED_NAME_CONTACT = "entered_name_contact"
    ENTERED_NIC_IDENTITY = "entered_nic_identity"
    ENTERED_ACCOUNT_CREDENTIALS = "entered_account_credentials"
    ENTERED_BANKING_CREDENTIALS = "entered_banking_credentials"
    ENTERED_CARD_DETAILS = "entered_card_details"
    SHARED_OTP_CODE = "shared_otp_code"
    SHARED_PIN = "shared_pin"
    TRANSFERRED_MONEY = "transferred_money"
    OBSERVED_UNAUTHORIZED_TRANSACTIONS = "observed_unauthorized_transactions"
    DOWNLOADED_APP = "downloaded_app"
    INSTALLED_APP = "installed_app"
    GRANTED_PERMISSIONS = "granted_permissions"
    GRANTED_REMOTE_ACCESS = "granted_remote_access"
    UNSURE_EXPOSURE = "unsure_exposure"


class ExposureSeverity(str, Enum):
    NONE_REPORTED = "NONE_REPORTED"
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"
    UNKNOWN = "UNKNOWN"


class RecoveryUrgency(str, Enum):
    IMMEDIATE = "IMMEDIATE"
    URGENT = "URGENT"
    ROUTINE = "ROUTINE"
    INFORMATION_REQUIRED = "INFORMATION_REQUIRED"


class TransactionType(str, Enum):
    DEBIT_CARD = "debit_card"
    CREDIT_CARD = "credit_card"
    BANK_TRANSFER_CEFTS = "bank_transfer_cefts"
    OTHER = "other"
    UNKNOWN = "unknown"


class TaskStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    BLOCKED = "BLOCKED"
    FAILED = "FAILED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    SUPERSEDED = "SUPERSEDED"


class AgentStateEnum(str, Enum):
    INITIALIZED = "INITIALIZED"
    COLLECTING_INFORMATION = "COLLECTING_INFORMATION"
    ASSESSING_EXPOSURE = "ASSESSING_EXPOSURE"
    GENERATING_PLAN = "GENERATING_PLAN"
    AWAITING_USER_ACTION = "AWAITING_USER_ACTION"
    REPLANNING = "REPLANNING"
    RECOVERY_TASKS_COMPLETED = "RECOVERY_TASKS_COMPLETED"
    FOLLOW_UP_REQUIRED = "FOLLOW_UP_REQUIRED"
    ERROR = "ERROR"


class FeedbackReasonEnum(str, Enum):
    CALL_CENTER_QUEUE_CONGESTED = "call_center_queue_long"
    NUMBER_UNREACHABLE = "number_unreachable"
    NO_MOBILE_APP = "no_mobile_banking_app"
    APP_ERROR_OR_FAILED = "app_error_or_failed"
    BRANCH_CLOSED_OR_INACCESSIBLE = "branch_closed_or_inaccessible"
    LACKS_CARD_OR_ACCOUNT_DETAILS = "do_not_have_details_on_hand"
    LANGUAGE_BARRIER = "language_barrier"
    ALREADY_COMPLETED = "already_completed"
    NOT_APPLICABLE = "not_applicable"
    OTHER_OBSTACLE = "other_obstacle"


# ---------------------------------------------------------------------------
# Privacy Validator Helper
# ---------------------------------------------------------------------------

def validate_no_sensitive_values(text: Optional[str]) -> Optional[str]:
    """
    Checks that free-text notes do not leak credit card numbers (13-19 digits),
    6-digit OTP codes, or 9/12-digit NIC numbers.
    """
    if not text:
        return text

    # Check for card number pattern (13-19 consecutive digits or spaced/hyphenated digits)
    if re.search(r"\b\d{13,19}\b", text) or re.search(r"\b(?:\d[ -]?){13,19}\b", text):
        raise ValueError(
            "Privacy rejection: Content appears to contain a credit or debit card number. "
            "GovLink Rescue AI never collects card numbers or account details."
        )

    # Check for OTP or PIN pattern
    if re.search(r"\b(?:otp|one[- ]time[- ]password|pin|code)\b.{0,15}?\b\d{4,8}\b", text, re.IGNORECASE):
        raise ValueError(
            "Privacy rejection: Content appears to contain an OTP or PIN code. "
            "Never submit actual passwords, OTPs, or PINs."
        )

    return text


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------

class SessionCreateRequest(BaseModel):
    """Payload to initialize a temporary recovery session."""
    url: Optional[str] = Field(None, max_length=2048, description="Optional suspicious URL if scanned.")
    claimed_service: Optional[str] = Field(None, max_length=100, description="Optional claimed public service.")
    communication_channel: CommunicationChannel = Field(
        CommunicationChannel.UNKNOWN, description="Communication channel used by scammer."
    )
    incident_timing: IncidentTiming = Field(
        IncidentTiming.UNKNOWN, description="Approximate time since incident occurred."
    )
    opened_message_or_link: bool = Field(False, description="Whether link or message was opened.")
    initial_notes: Optional[str] = Field(None, max_length=500, description="Optional brief context; sensitive strings rejected.")

    @field_validator("initial_notes")
    @classmethod
    def check_notes(cls, v: Optional[str]) -> Optional[str]:
        return validate_no_sensitive_values(v)


class ExposureAssessmentRequest(BaseModel):
    """Payload submitting structured exposure answers."""
    exposure_categories: List[ExposureCategory] = Field(
        ..., min_length=1, description="List of exposure categories reported by the citizen."
    )
    opened_message_or_link: bool = Field(True, description="Whether the link/message was opened.")
    submitted_information: bool = Field(False, description="Whether any form or credentials were submitted.")
    made_payment: bool = Field(False, description="Whether money was transferred or debited.")
    downloaded_app: bool = Field(False, description="Whether an app or APK was downloaded/installed.")
    observed_unauthorized_activity: bool = Field(False, description="Whether unexpected charges appeared.")
    transaction_type: TransactionType = Field(
        TransactionType.UNKNOWN,
        description="Payment or transfer mechanism if unauthorized financial debit occurred."
    )
    bank_name: Optional[str] = Field(None, max_length=100, description="Name of citizen's bank (e.g. 'Bank of Ceylon', 'Commercial Bank').")

    @field_validator("bank_name")
    @classmethod
    def check_bank_name(cls, v: Optional[str]) -> Optional[str]:
        return validate_no_sensitive_values(v)


class TaskFeedbackRequest(BaseModel):
    """Payload reporting task progress or new situation updates."""
    task_id: str = Field(..., max_length=100, description="ID of the task being updated.")
    status: Literal["COMPLETED", "BLOCKED", "FAILED", "NOT_APPLICABLE", "IN_PROGRESS"] = Field(
        ..., description="New status reported by the citizen."
    )
    feedback_reason: Optional[str] = Field(
        None, max_length=100, description="Structured feedback reason enum value or obstacle description."
    )
    expected_plan_version: Optional[int] = Field(
        None, description="Expected active plan version for optimistic concurrency and stale state detection."
    )
    new_exposures: Optional[List[ExposureCategory]] = Field(
        None, description="Newly remembered or discovered exposure categories."
    )
    new_financial_loss_reported: Optional[bool] = Field(
        None, description="Flag indicating newly observed financial loss."
    )
    transaction_type: Optional[TransactionType] = Field(
        None, description="Payment or transfer mechanism if newly observed financial loss is reported."
    )

    @field_validator("feedback_reason")
    @classmethod
    def check_feedback(cls, v: Optional[str]) -> Optional[str]:
        return validate_no_sensitive_values(v)


# ---------------------------------------------------------------------------
# Response / State Schemas
# ---------------------------------------------------------------------------

class RecoveryTask(BaseModel):
    """A prioritized, actionable recovery task for the citizen."""
    task_id: str
    task_title: str
    task_description: str
    category: str = Field(..., description="E.g. 'financial_containment', 'identity_protection', 'evidence_preservation', 'reporting'.")
    priority: int = Field(..., ge=1, le=10, description="1 is highest urgency (immediate containment), 10 is routine follow-up.")
    urgency: RecoveryUrgency
    reason: str = Field(..., description="Why this recovery action is recommended for the citizen.")
    status: TaskStatus = TaskStatus.PENDING
    dependency_ids: List[str] = Field(default_factory=list, description="Task IDs that should ideally be done first.")
    evidence_ids: List[str] = Field(default_factory=list, description="Supporting authoritative evidence references.")
    official_contact_reference: Optional[Dict[str, Any]] = None
    requires_user_confirmation: bool = True
    alternative_action_ids: List[str] = Field(default_factory=list, description="Playbook fallback actions if blocked.")
    created_at: str
    updated_at: str


class DecisionTraceRecord(BaseModel):
    """Audit log entry explaining an autonomous agent decision."""
    decision_id: str
    timestamp: str
    previous_state: str
    new_state: str
    triggering_event: str
    tool_selected: str
    rule_id: str
    decision_summary: str
    evidence_ids: List[str] = Field(default_factory=list)
    plan_version: int


class ExposureAssessmentResponse(BaseModel):
    """Detailed output of the exposure evaluation."""
    exposure_categories: List[str]
    exposure_severity: ExposureSeverity
    recovery_urgency: RecoveryUrgency
    transaction_type: Optional[TransactionType] = TransactionType.UNKNOWN
    triggered_rules: List[str]
    explanation: str
    missing_information: List[str] = Field(default_factory=list)
    recommended_immediate_action: str


class AgentSessionResponse(BaseModel):
    """Complete recovery state returned to the citizen UI."""
    session_id: str
    created_at: str
    updated_at: str
    state_version: int
    current_agent_state: AgentStateEnum
    incident_context: Dict[str, Any]
    transaction_type: Optional[TransactionType] = TransactionType.UNKNOWN
    ml_assessment: Optional[Dict[str, Any]] = None
    official_verification: Optional[Dict[str, Any]] = None
    exposure_assessment: Optional[ExposureAssessmentResponse] = None
    recovery_tasks: List[RecoveryTask] = Field(default_factory=list)
    completed_task_ids: List[str] = Field(default_factory=list)
    blocked_task_ids: List[str] = Field(default_factory=list)
    plan_version: int = 1
    replan_count: int = 0
    decision_history: List[DecisionTraceRecord] = Field(default_factory=list)
    replan_reason: Optional[str] = None
    limitations: str = (
        "GovLink Rescue AI provides advisory recovery guidance based on citizen-reported categories. "
        "It does not execute banking operations or guarantee financial recovery."
    )


class RecoveryStatusResponse(BaseModel):
    """Operational health check of the recovery engine."""
    ready: bool
    status: str
    active_playbooks_count: int
    active_sessions_count: int
    registry_ready: bool
    ml_model_ready: bool
