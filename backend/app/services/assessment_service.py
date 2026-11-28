"""
GovLink Rescue AI - Combined Assessment Service
Team TriNex | InnovaX Agentic AI Competition

Synthesizes machine learning phishing risk scores and official registry evidence
into explainable, responsible citizen guidance using deterministic rules.
- Strictly preserves the original ML score (never forced to zero or suppressed).
- Never certifies any URL or transaction as completely safe.
- Accurately reports unregistered hostnames without claiming omniscience.
- Implements Cases A through F with precise, responsible citizen guidance.
"""
from typing import Dict, Any, Optional


class CombinedAssessmentService:
    """
    Combines statistical machine learning scores and evidence-based registry checks.
    """

    @staticmethod
    def assess(
        ml_prediction: Dict[str, Any],
        verification_result: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Determines the unified verdict and citizen advisory.

        Args:
            ml_prediction: Output from PhishingPredictionService.
            verification_result: Output from ServiceVerificationService.

        Returns:
            Dict containing verdict_category, verdict_title, explanation, and recommended_action.
        """
        phishing_prob = float(ml_prediction.get("phishing_probability", 0.0))
        risk_level = ml_prediction.get("risk_level", "low")  # "low", "suspicious", "high"
        
        hostname_status = verification_result.get("hostname_status", "unknown_hostname")
        service_status = verification_result.get("service_status", "insufficient_evidence")
        procedure_status = verification_result.get("procedure_status", "insufficient_evidence")
        
        conflicting_evidence = verification_result.get("conflicting_evidence", [])

        # -------------------------------------------------------------
        # Case E: Explicit Procedure Conflict or Service Mismatch
        # -------------------------------------------------------------
        if procedure_status == "procedure_mismatch" or service_status == "service_mismatch":
            conflict_detail = " ".join(conflicting_evidence) if conflicting_evidence else (
                "The submitted claim or requested payment method conflicts directly with documented "
                "Sri Lankan statutory procedures."
            )
            return {
                "verdict_category": "procedural_conflict",
                "verdict_title": "Documented Official Procedure Conflict",
                "explanation": conflict_detail,
                "recommended_action": (
                    "Do not proceed with the requested transaction. According to documented statutory procedures "
                    "and official guidelines, official traffic fine settlements and government services do not "
                    "authorize payment via cryptocurrency, gift cards, or direct transfers to personal bank accounts. "
                    "Verify traffic fine settlements directly at an authorized Post Office counter or via official Police divisions."
                ),
            }

        # -------------------------------------------------------------
        # Case F: Registry Unavailable or Stale Evidence
        # -------------------------------------------------------------
        if hostname_status in ("registry_unavailable", "stale_evidence"):
            return {
                "verdict_category": "verification_incomplete",
                "verdict_title": "Official Registry Verification Incomplete",
                "explanation": (
                    "Official registry verification could not be completed or evidence requires audit. "
                    "Do not rely on machine learning scores alone to determine legitimacy."
                ),
                "recommended_action": (
                    "Independently verify this service through a trusted official channel, such as the "
                    "Government Information Centre (dial 1919 islandwide), before submitting credentials or payments."
                ),
            }

        # -------------------------------------------------------------
        # Case A: Low ML Risk + Verified Hostname
        # -------------------------------------------------------------
        if risk_level == "low" and hostname_status == "verified_hostname":
            return {
                "verdict_category": "verified_portal_low_risk",
                "verdict_title": "Official Registry Match (Low ML Risk)",
                "explanation": (
                    "This hostname matches a currently verified registry record. The specific request or "
                    "transaction has not been independently verified."
                ),
                "recommended_action": (
                    "If you initiated this visit, ensure you are accessing the intended service. If you received "
                    "this link unexpectedly via SMS or messaging apps, independently confirm with the relevant "
                    "department before making payments or entering personal details."
                ),
            }

        # -------------------------------------------------------------
        # Case C: High or Suspicious ML Risk + Verified Hostname
        # (Preserves ML score; explains the structural anomaly!)
        # -------------------------------------------------------------
        if risk_level in ("high", "suspicious") and hostname_status == "verified_hostname":
            return {
                "verdict_category": "verified_portal_anomaly_warning",
                "verdict_title": "Official Hostname Match with Anomaly Warning",
                "explanation": (
                    "This hostname matches a currently verified registry record, but the machine learning "
                    "model detected unusual URL characteristics (such as a non-standard port or unusual path structure). "
                    "The machine learning risk score is preserved and has not been overridden."
                ),
                "recommended_action": (
                    "Exercise caution. Check the address bar carefully to ensure no unauthorized redirects occur. "
                    "If you received this URL in an unsolicited payment request, verify the exact communication with "
                    "the department's official hotline before proceeding."
                ),
            }

        # -------------------------------------------------------------
        # Case B: High or Suspicious ML Risk + Unknown Hostname
        # -------------------------------------------------------------
        if risk_level in ("high", "suspicious") and hostname_status == "unknown_hostname":
            return {
                "verdict_category": "high_risk_unverified",
                "verdict_title": "High Phishing Risk (Not Found in Official Registry)",
                "explanation": (
                    "The URL exhibits structural and lexical anomalies consistent with phishing patterns, "
                    "and this hostname was not found in our current official service registry."
                ),
                "recommended_action": (
                    "Do not click this link, enter personal information, or make payments. Official Sri Lankan "
                    "government notices for traffic fines can be verified through official police stations, Post Offices, or by calling 1919."
                ),
            }

        # -------------------------------------------------------------
        # Case D: Low ML Risk + Unknown Hostname
        # -------------------------------------------------------------
        return {
            "verdict_category": "unverified_hostname_low_ml",
            "verdict_title": "Not Found in Official Registry (Low ML Risk)",
            "explanation": (
                "The machine learning model detected fewer lexical anomalies, but this hostname was not found "
                "in our current official service registry. Absence from this registry does not definitively prove "
                "a site is illegitimate, nor does a low ML score guarantee safety."
            ),
            "recommended_action": (
                "Exercise caution. Independently confirm the organization's authentic web address through the Government "
                "Information Centre directory (dial 1919 islandwide) before entering personal data or financial details."
            ),
        }
