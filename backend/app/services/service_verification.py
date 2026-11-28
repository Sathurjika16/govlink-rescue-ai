"""
GovLink Rescue AI - Official Hostname & Service Verification Service
Team TriNex | InnovaX Agentic AI Competition

Performs secure, evidence-based verification of submitted URLs against
the authoritative Sri Lankan government services registry.
- Exact normalized hostname matching (case-insensitive, trailing dot stripped).
- Defeats subdomain spoofing, userinfo deception, and lookalike attacks.
- Never visits user-submitted URLs.
- Evaluates claimed services and payment procedures independently of ML scores.
"""
import re
import idna
import logging
from urllib.parse import urlparse
from typing import Dict, Any, List, Optional

from app.services.official_registry import OfficialRegistryService, get_official_registry_service
from app.schemas.official_registry import OfficialServiceRecord

logger = logging.getLogger("govlink.service_verification")


def normalize_hostname(raw_url: str) -> Dict[str, Any]:
    """
    Safely extracts and normalizes the target hostname from a URL string.
    Protects against userinfo spoofing, trailing dots, IDNA punycode, and explicit ports.

    Returns:
        Dict containing:
        - normalized_hostname: clean lowercase ASCII hostname
        - display_hostname: unicode display string
        - explicit_port: integer port or None
        - has_userinfo: boolean indicating whether credentials/userinfo was embedded
        - is_valid: boolean
        - error: Optional error message
    """
    if not raw_url or not isinstance(raw_url, str) or not raw_url.strip():
        return {
            "normalized_hostname": "",
            "display_hostname": "",
            "explicit_port": None,
            "has_userinfo": False,
            "is_valid": False,
            "error": "URL is empty",
        }

    clean_url = raw_url.strip()

    # Prepend scheme if missing for consistent URL parsing
    parse_url = clean_url
    if "://" not in clean_url:
        parse_url = f"http://{clean_url}"

    try:
        parsed = urlparse(parse_url)
    except Exception as e:
        return {
            "normalized_hostname": "",
            "display_hostname": "",
            "explicit_port": None,
            "has_userinfo": False,
            "is_valid": False,
            "error": f"URL parsing error: {e}",
        }

    # Extract netloc
    netloc = parsed.netloc

    # Check and strip userinfo (e.g. "gov.lk@attacker.com" -> netloc is "attacker.com")
    has_userinfo = "@" in netloc
    if has_userinfo:
        netloc = netloc.split("@", 1)[1]

    # Extract explicit port
    explicit_port = None
    if ":" in netloc:
        parts = netloc.split(":", 1)
        netloc = parts[0]
        try:
            explicit_port = int(parts[1])
        except ValueError:
            pass

    # Normalize hostname: lowercase, strip trailing dot
    raw_host = (netloc or parsed.path.split("/")[0]).strip().lower().rstrip(".")

    if not raw_host:
        return {
            "normalized_hostname": "",
            "display_hostname": "",
            "explicit_port": explicit_port,
            "has_userinfo": has_userinfo,
            "is_valid": False,
            "error": "Failed to resolve hostname",
        }

    # Decode IDNA / Punycode to ASCII and Unicode display
    try:
        ascii_host = idna.encode(raw_host).decode("ascii")
        unicode_host = idna.decode(ascii_host)
    except Exception:
        ascii_host = raw_host
        unicode_host = raw_host

    return {
        "normalized_hostname": ascii_host,
        "display_hostname": unicode_host,
        "explicit_port": explicit_port,
        "has_userinfo": has_userinfo,
        "is_valid": True,
        "error": None,
    }


class ServiceVerificationService:
    """
    Evaluates submitted URLs and optional service claims against the official registry.
    """

    def __init__(self, registry_service: Optional[OfficialRegistryService] = None):
        self.registry = registry_service or get_official_registry_service()

    def verify(
        self,
        url: str,
        claimed_service: Optional[str] = None,
        claimed_organisation: Optional[str] = None,
        claimed_payment_method: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Executes multi-dimensional verification.

        Args:
            url: The submitted target URL.
            claimed_service: Optional claimed government service ID.
            claimed_organisation: Optional claimed department title.
            claimed_payment_method: Optional claimed payment method.

        Returns:
            Dict conforming to the official verification output schema.
        """
        norm_info = normalize_hostname(url)
        hostname = norm_info["normalized_hostname"]

        # Check registry readiness
        if not self.registry.is_ready:
            return {
                "hostname": hostname or "unknown",
                "hostname_status": "registry_unavailable",
                "service_status": "insufficient_evidence",
                "procedure_status": "insufficient_evidence",
                "matched_service": None,
                "evidence": [],
                "conflicting_evidence": [],
                "registry_version": "unavailable",
                "verification_status": "registry_unavailable",
                "limitations": "Official registry is currently unavailable.",
            }

        if not norm_info["is_valid"] or not hostname:
            return {
                "hostname": "invalid_url",
                "hostname_status": "unknown_hostname",
                "service_status": "insufficient_evidence",
                "procedure_status": "insufficient_evidence",
                "matched_service": None,
                "evidence": [],
                "conflicting_evidence": [],
                "registry_version": self.registry.get_status().get("version", "1.0.0"),
                "verification_status": "unknown_hostname",
                "limitations": "Invalid URL structure.",
            }

        # 1. Exact Hostname Matching
        matching_services = self.registry.find_services_by_hostname(hostname)
        matched_service: Optional[OfficialServiceRecord] = None
        hostname_status = "unknown_hostname"

        if matching_services:
            # Check if any matching service has stale evidence
            matched_service = matching_services[0]
            if self.registry.is_service_stale(matched_service.service_id):
                hostname_status = "stale_evidence"
            else:
                hostname_status = "verified_hostname"
        else:
            hostname_status = "unknown_hostname"

        # 2. Claimed Service Verification
        service_status = "insufficient_evidence"
        conflicting_evidence: List[str] = []

        clean_claimed_service = claimed_service.strip().lower() if claimed_service else None
        clean_payment_method = claimed_payment_method.strip().lower() if claimed_payment_method else None

        if clean_claimed_service:
            # Look up claimed service in registry
            registered_claimed = self.registry.get_service_by_id(clean_claimed_service)
            if matched_service:
                # If hostname is verified, does it offer the claimed service?
                matching_ids = {s.service_id for s in matching_services}
                if clean_claimed_service in matching_ids:
                    service_status = "verified_service"
                    matched_service = next(s for s in matching_services if s.service_id == clean_claimed_service)
                else:
                    service_status = "service_mismatch"
                    conflicting_evidence.append(
                        f"The hostname '{hostname}' is officially registered for '{matched_service.service_name}', "
                        f"which conflicts with the claimed service '{clean_claimed_service}'."
                    )
            else:
                # Hostname is unknown; the claim cannot be verified on this domain
                service_status = "insufficient_evidence"
                if registered_claimed:
                    conflicting_evidence.append(
                        f"The service '{registered_claimed.service_name}' is officially registered on "
                        f"'{', '.join(registered_claimed.verified_hostnames)}', NOT on '{hostname}'."
                    )

        # 3. Payment Procedure Verification
        procedure_status = "insufficient_evidence"

        if clean_payment_method:
            target_service = matched_service or (
                self.registry.get_service_by_id(clean_claimed_service) if clean_claimed_service else None
            )

            if target_service:
                # Check for documented fraudulent payment methods
                fraudulent_methods = {m.lower() for m in target_service.unsupported_fraudulent_methods}
                supported_methods = {m.lower() for m in target_service.supported_payment_methods}

                # Normalize user input for comparison
                is_fraud = any(bad in clean_payment_method for bad in [
                    "crypto", "bitcoin", "usdt", "gift_card", "personal_bank", "personal_account", "telegram", "whatsapp"
                ]) or (clean_payment_method in fraudulent_methods)

                if is_fraud:
                    procedure_status = "procedure_mismatch"
                    conflicting_evidence.append(
                        f"The claimed payment method '{claimed_payment_method}' is not documented as an authorized "
                        f"payment method for this service in official records. Documented authorized payment channels for "
                        f"'{target_service.service_name}' include: {', '.join(target_service.supported_payment_methods)}. "
                        f"Demands for cryptocurrency, gift cards, or direct transfers to personal accounts conflict "
                        f"with documented statutory procedures."
                    )
                elif clean_payment_method in supported_methods or any(s in clean_payment_method for s in supported_methods):
                    procedure_status = "verified_procedure"
                else:
                    procedure_status = "insufficient_evidence"
            else:
                # No service context available to check procedure
                procedure_status = "insufficient_evidence"

        # Format evidence list
        evidence_list = []
        if matched_service:
            for ev in matched_service.evidence:
                evidence_list.append({
                    "evidence_id": ev.evidence_id,
                    "source_url": ev.source_url,
                    "source_title": ev.source_title,
                    "supporting_statement": ev.supporting_statement,
                    "verified_at": ev.verified_at,
                    "review_due_at": ev.review_due_at,
                    "verification_status": ev.verification_status,
                })

        # Backward compatibility verification_status mapping
        if procedure_status == "procedure_mismatch":
            overall_status = "procedure_mismatch"
        elif service_status == "service_mismatch":
            overall_status = "service_mismatch"
        elif hostname_status == "verified_hostname":
            overall_status = "verified_hostname"
        elif hostname_status == "stale_evidence":
            overall_status = "stale_evidence"
        else:
            overall_status = "unknown_hostname"

        # Format matched service summary
        service_summary = None
        if matched_service:
            service_summary = {
                "service_id": matched_service.service_id,
                "service_name": matched_service.service_name,
                "organisation": matched_service.organisation,
                "category": matched_service.category,
                "description": matched_service.description,
                "official_procedure": matched_service.official_procedure,
                "official_contact_channels": matched_service.official_contact_channels.model_dump(),
                "supported_payment_methods": matched_service.supported_payment_methods,
                "limitations": matched_service.limitations,
            }

        return {
            "hostname": hostname,
            "hostname_status": hostname_status,
            "service_status": service_status,
            "procedure_status": procedure_status,
            "matched_service": service_summary,
            "evidence": evidence_list,
            "conflicting_evidence": conflicting_evidence,
            "registry_version": self.registry.get_status().get("version", "1.0.0"),
            "verification_status": overall_status,
            "limitations": matched_service.limitations if matched_service else "Hostname not found in current official registry.",
        }


# Global singleton instance
_service_verification_instance: Optional[ServiceVerificationService] = None


def get_service_verification_service() -> ServiceVerificationService:
    """Returns singleton instance of the ServiceVerificationService."""
    global _service_verification_instance
    if _service_verification_instance is None:
        _service_verification_instance = ServiceVerificationService()
    return _service_verification_instance


def reset_service_verification_service() -> None:
    """Resets singleton instance."""
    global _service_verification_instance
    _service_verification_instance = None
