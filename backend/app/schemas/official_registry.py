"""
Pydantic Schemas for Official Sri Lankan Government Services Registry
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition
"""
from typing import List, Optional, Literal, Dict, Any
from pydantic import BaseModel, Field, field_validator


class EvidenceRecord(BaseModel):
    """
    Individual verified evidence record backing an official government service claim.
    """
    evidence_id: str = Field(..., description="Unique evidence tracking identifier.")
    source_url: str = Field(..., description="Authoritative primary source URL (must use HTTPS).")
    source_title: str = Field(..., description="Title or description of the primary government document.")
    supporting_statement: str = Field(..., description="Specific verified factual statement from the source.")
    publication_date: Optional[str] = Field(None, description="Document publication or circular date.")
    verified_at: str = Field(..., description="Date on which this evidence was independently verified (YYYY-MM-DD).")
    review_due_at: str = Field(..., description="Date by which evidence must be re-audited (YYYY-MM-DD).")
    verification_status: Literal["verified", "pending_verification"] = Field(
        "verified", description="Current validation state of this evidence."
    )
    limitations: Optional[str] = Field(None, description="Specific procedural or geographic limitations.")

    @field_validator("source_url")
    @classmethod
    def validate_secure_source(cls, v: str) -> str:
        if not v.startswith("https://"):
            raise ValueError(f"Evidence source URL '{v}' must use secure HTTPS protocol.")
        return v


class OfficialContactChannels(BaseModel):
    """
    Official verified contact channels categorized by operational purpose.
    """
    emergency: Optional[str] = Field(None, description="Urgent emergency hotline (e.g. 119 for Police).")
    general_inquiries: Optional[str] = Field(None, description="General public inquiry telephone number.")
    cyber_incident_reporting: Optional[str] = Field(None, description="Cybercrime or phishing hotline (e.g. 101 for CERT).")
    email: Optional[str] = Field(None, description="Official government institutional email address.")
    national_citizen_hotline: Optional[str] = Field("1919", description="National Government Information Centre (GIC) 1919.")


class OfficialServiceRecord(BaseModel):
    """
    Authoritative record for an official Sri Lankan government service.
    """
    service_id: str = Field(..., description="Unique machine-readable service identifier.")
    service_name: str = Field(..., description="Full descriptive service title.")
    organisation: str = Field(..., description="Responsible official government department or agency.")
    category: str = Field(..., description="Functional administrative category.")
    description: str = Field(..., description="Official overview of the public service.")
    verified_hostnames: List[str] = Field(..., min_length=1, description="List of exact verified hostnames.")
    approved_service_paths: List[str] = Field(default_factory=list, description="Approved path prefixes on verified hosts.")
    supported_payment_methods: List[str] = Field(default_factory=list, description="Legitimate, officially supported payment methods.")
    unsupported_fraudulent_methods: List[str] = Field(default_factory=list, description="Explicitly documented fraudulent payment methods.")
    official_procedure: str = Field(..., description="Step-by-step statutory citizen procedure.")
    official_contact_channels: OfficialContactChannels = Field(default_factory=OfficialContactChannels)
    evidence: List[EvidenceRecord] = Field(..., min_length=1, description="Primary sources supporting this service.")
    verification_state: Literal["verified", "pending_verification", "stale"] = Field("verified")
    limitations: Optional[str] = Field(None, description="Geographic, pilot, or jurisdiction constraints.")
    supported_languages: List[str] = Field(default_factory=lambda: ["en", "si", "ta"])

    @field_validator("verified_hostnames")
    @classmethod
    def validate_hostnames(cls, v: List[str]) -> List[str]:
        cleaned = []
        for h in v:
            norm = h.strip().lower().rstrip(".")
            if not norm or "://" in norm or "/" in norm:
                raise ValueError(f"Invalid hostname format '{h}'. Must be a bare hostname.")
            cleaned.append(norm)
        return cleaned


class RegistryMetadata(BaseModel):
    """
    Registry metadata and administrative policy specification.
    """
    registry_version: str = Field(..., description="Semantic version of the registry specification.")
    last_updated: str = Field(..., description="Date of last registry revision.")
    verified_records_count: int = Field(..., description="Total count of active verified records.")
    registry_scope: str = Field(..., description="Target administrative scope of this registry.")
    data_source_policy: str = Field(..., description="Policy governing evidence inclusion and exclusion.")


class OfficialRegistryData(BaseModel):
    """
    Root document schema for official_services.json.
    """
    metadata: RegistryMetadata
    services: List[OfficialServiceRecord]
