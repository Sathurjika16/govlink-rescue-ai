"""
Pydantic Schemas for Phishing URL Scanning and Evidence-Based Verification
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition
"""
import re
from typing import Any, List, Literal, Optional, Dict
from pydantic import BaseModel, Field, field_validator


class URLScanRequest(BaseModel):
    """
    Request payload for URL phishing scan and official service verification.
    Accepts URL with optional citizen-supplied service claims.
    """
    url: str = Field(
        ...,
        min_length=1,
        max_length=2048,
        description="Target URL to analyze for impersonation and phishing risks.",
        examples=["http://govpay-trafficfines-online.com/pay"],
    )
    claimed_service: Optional[str] = Field(
        None,
        description="Optional claimed government service identifier (e.g. 'govpay_traffic_fines').",
        examples=["govpay_traffic_fines"],
    )
    claimed_organisation: Optional[str] = Field(
        None,
        description="Optional claimed government department or agency.",
        examples=["Sri Lanka Police"],
    )
    claimed_payment_method: Optional[str] = Field(
        None,
        description="Optional claimed payment method (e.g. 'lankapay', 'cryptocurrency', 'gift_cards').",
        examples=["cryptocurrency"],
    )

    @field_validator("url", mode="before")
    @classmethod
    def validate_url_syntax(cls, v: Any) -> str:
        if not isinstance(v, str):
            raise ValueError("URL must be a valid string.")
        
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("URL cannot be empty or whitespace only.")
        
        if len(cleaned) > 2048:
            raise ValueError("URL exceeds the maximum allowed length of 2048 characters.")

        # Reject control characters (\x00-\x1f and \x7f)
        if any(ord(c) < 32 or ord(c) == 127 for c in cleaned):
            raise ValueError("URL contains invalid control characters.")

        # Check for scheme presence:
        if "://" in cleaned:
            scheme = cleaned.split("://", 1)[0].lower()
            if scheme not in ("http", "https"):
                raise ValueError(
                    f"Unsupported URL scheme '{scheme}'. Only HTTP and HTTPS URLs are accepted."
                )
        elif ":" in cleaned:
            prefix, after_colon = cleaned.split(":", 1)
            prefix_lower = prefix.lower()
            if not re.match(r"^\d+(/|$)", after_colon):
                if "." not in prefix_lower and not prefix_lower.isdigit():
                    if prefix_lower not in ("http", "https"):
                        raise ValueError(
                            f"Unsupported URL scheme '{prefix_lower}'. Only HTTP and HTTPS URLs are accepted."
                        )

        return cleaned


class EvidenceItem(BaseModel):
    """Evidence citation item backing an official service match."""
    evidence_id: str
    source_url: str
    source_title: str
    supporting_statement: str
    verified_at: str
    review_due_at: str
    verification_status: str


class MatchedServiceSummary(BaseModel):
    """Summary of a verified government service record."""
    service_id: str
    service_name: str
    organisation: str
    category: str
    description: str
    official_procedure: str
    official_contact_channels: Dict[str, Any]
    supported_payment_methods: List[str]
    limitations: Optional[str] = None


class OfficialVerificationResponse(BaseModel):
    """Structured evidence-based verification result."""
    hostname_status: Literal["verified_hostname", "unknown_hostname", "stale_evidence", "registry_unavailable"] = Field(
        ..., description="Verification status of the evaluated hostname."
    )
    service_status: Literal["verified_service", "service_mismatch", "insufficient_evidence"] = Field(
        ..., description="Verification status of the claimed service."
    )
    procedure_status: Literal["verified_procedure", "procedure_mismatch", "insufficient_evidence"] = Field(
        ..., description="Verification status of the claimed payment method or procedure."
    )
    matched_service: Optional[MatchedServiceSummary] = Field(
        None, description="Details of the official registered service if hostname or claim matches."
    )
    evidence: List[EvidenceItem] = Field(
        default_factory=list, description="Authoritative primary source citations supporting the match."
    )
    conflicting_evidence: List[str] = Field(
        default_factory=list, description="Documented procedural or service conflicts detected."
    )
    registry_version: str = Field("1.0.0", description="Version of the official services registry.")
    limitations: Optional[str] = Field(None, description="Applicable procedural or geographic limitations.")


class CombinedAssessmentResponse(BaseModel):
    """Unified verdict combining statistical ML score and official registry evidence."""
    verdict_category: str = Field(
        ..., description="Category identifier for the combined assessment."
    )
    verdict_title: str = Field(
        ..., description="Citizen-facing summary verdict title."
    )
    explanation: str = Field(
        ..., description="Responsible, evidence-grounded explanation of the combined verdict."
    )
    recommended_action: str = Field(
        ..., description="Actionable, safe next step for the citizen."
    )


class URLScanResponse(BaseModel):
    """
    Structured response for URL phishing analysis and official service verification.
    """
    hostname: str = Field(
        ...,
        description="Extracted target hostname analyzed by the system.",
        examples=["govpay-trafficfines-online.com"],
    )
    phishing_probability: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Estimated probability score (0.0 to 1.0) predicting phishing risk.",
        examples=[0.92],
    )
    risk_level: Literal["low", "suspicious", "high"] = Field(
        ...,
        description="Operational risk category determined by calibrated probability thresholds.",
        examples=["high"],
    )
    prediction: Literal["legitimate", "phishing"] = Field(
        ...,
        description="Model binary classification decision.",
        examples=["phishing"],
    )
    model_name: str = Field(
        ...,
        description="Name of the trained machine learning model.",
        examples=["GovLink Rescue AI - Phishing URL Detector"],
    )
    model_version: str = Field(
        ...,
        description="Version string of the serialized model artifact.",
        examples=["1.0.0"],
    )
    risk_indicators: List[str] = Field(
        default_factory=list,
        description="Observed lexical and structural URL characteristics.",
        examples=["Insecure plain HTTP connection."],
    )
    verification_status: str = Field(
        ...,
        description="Overall verification status for backward compatibility (e.g. 'verified_hostname', 'unknown_hostname', 'service_mismatch', 'procedure_mismatch').",
        examples=["unknown_hostname"],
    )
    official_verification: OfficialVerificationResponse = Field(
        ...,
        description="Structured multi-dimensional official registry verification result.",
    )
    combined_assessment: CombinedAssessmentResponse = Field(
        ...,
        description="Unified verdict synthesizing ML score and official registry evidence.",
    )
    recommended_action: str = Field(
        ...,
        description="Top-level citizen safety recommendation.",
    )
    disclaimer: str = Field(
        default="ML risk estimates and registry verification do not guarantee website or transaction safety.",
        description="Security advisory outlining model scope and citizen precautions.",
    )


class ModelReadinessResponse(BaseModel):
    """Response schema for model readiness probe."""
    ready: bool
    status: str
    model_name: Optional[str] = None
    model_version: Optional[str] = None
    model_type: Optional[str] = None
    feature_count: Optional[int] = None


class RegistryStatusResponse(BaseModel):
    """Response schema for official registry metadata."""
    ready: bool
    status: str
    version: Optional[str] = None
    last_updated: Optional[str] = None
    total_services: int = 0
    stale_services_count: int = 0
    scope: Optional[str] = None
