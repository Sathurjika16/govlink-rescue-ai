"""
GovLink Rescue AI - Deterministic Exposure Risk & Urgency Assessor
Team TriNex | InnovaX Agentic AI Competition

Evaluates citizen-reported exposure categories, incident timing, and financial observations
to determine exposure severity and recovery urgency.
- Strictly deterministic; no unsupported probabilistic compromise claims.
- Never downgrades exposure severity because a URL has low ML risk or a verified hostname.
- Generates actionable explanations and triggered rule identifiers.
"""
from typing import Dict, List, Optional, Any, Set

from app.schemas.recovery import (
    ExposureCategory,
    ExposureSeverity,
    RecoveryUrgency,
    TransactionType,
    ExposureAssessmentResponse,
)


class ExposureAssessor:
    """
    Evaluates citizen exposure severity and recovery urgency deterministically.
    """

    CRITICAL_CATEGORIES: Set[str] = {
        ExposureCategory.SHARED_OTP_CODE.value,
        ExposureCategory.SHARED_PIN.value,
        ExposureCategory.ENTERED_BANKING_CREDENTIALS.value,
        ExposureCategory.OBSERVED_UNAUTHORIZED_TRANSACTIONS.value,
        ExposureCategory.GRANTED_REMOTE_ACCESS.value,
    }

    HIGH_CATEGORIES: Set[str] = {
        ExposureCategory.ENTERED_CARD_DETAILS.value,
        ExposureCategory.ENTERED_ACCOUNT_CREDENTIALS.value,
        ExposureCategory.INSTALLED_APP.value,
        ExposureCategory.GRANTED_PERMISSIONS.value,
    }

    MODERATE_CATEGORIES: Set[str] = {
        ExposureCategory.ENTERED_NIC_IDENTITY.value,
        ExposureCategory.TRANSFERRED_MONEY.value,
    }

    LOW_CATEGORIES: Set[str] = {
        ExposureCategory.ENTERED_NAME_CONTACT.value,
        ExposureCategory.CLICKED_LINK_ONLY.value,
    }

    @classmethod
    def assess(
        cls,
        exposure_categories: List[str],
        incident_timing: str = "unknown",
        opened_link: bool = True,
        submitted_information: bool = False,
        made_payment: bool = False,
        observed_unauthorized: bool = False,
        ml_risk_level: Optional[str] = None,
        hostname_status: Optional[str] = None,
        transaction_type: Optional[str] = "unknown",
    ) -> ExposureAssessmentResponse:
        """
        Calculates exposure severity and urgency deterministically.
        """
        cat_set = {c.lower() for c in exposure_categories}
        triggered_rules: List[str] = []
        missing_info: List[str] = []

        # -------------------------------------------------------------
        # 1. Evaluate Exposure Severity
        # -------------------------------------------------------------
        severity = ExposureSeverity.UNKNOWN
        explanation_parts: List[str] = []

        # Check whether OTP was banking or telecom/service
        is_banking_context = (
            ExposureCategory.ENTERED_CARD_DETAILS.value in cat_set
            or ExposureCategory.ENTERED_BANKING_CREDENTIALS.value in cat_set
            or made_payment
            or observed_unauthorized
        )

        if not cat_set or (len(cat_set) == 1 and ExposureCategory.RECEIVED_MESSAGE_ONLY.value in cat_set):
            if not opened_link and not submitted_information and not made_payment:
                severity = ExposureSeverity.NONE_REPORTED
                triggered_rules.append("RULE-EXP-NONE-MSG")
                explanation_parts.append(
                    "No link interaction, credential submission, or financial transaction was reported. "
                    "Risk of direct compromise is currently minimal."
                )
            else:
                severity = ExposureSeverity.LOW
                triggered_rules.append("RULE-EXP-LOW-CLICK")
                explanation_parts.append(
                    "Link was opened but no credentials or financial data were reported as submitted."
                )

        elif cat_set.intersection(cls.CRITICAL_CATEGORIES):
            severity = ExposureSeverity.CRITICAL
            matched_critical = list(cat_set.intersection(cls.CRITICAL_CATEGORIES))
            triggered_rules.append(f"RULE-EXP-CRIT-{matched_critical[0].upper()}")
            
            if ExposureCategory.SHARED_OTP_CODE.value in cat_set and not is_banking_context:
                explanation_parts.append(
                    "Service / telecom authentication code (OTP) reported shared. "
                    "Immediate risk of telecom SIM-swap, mobile line hijacking, or portal takeover."
                )
            else:
                explanation_parts.append(
                    f"Critical authentication exposure reported ({', '.join(matched_critical)}). "
                    "Immediate unauthorized financial access or active account takeover is possible."
                )

        elif cat_set.intersection(cls.HIGH_CATEGORIES):
            severity = ExposureSeverity.HIGH
            matched_high = list(cat_set.intersection(cls.HIGH_CATEGORIES))
            triggered_rules.append(f"RULE-EXP-HIGH-{matched_high[0].upper()}")
            explanation_parts.append(
                f"High-risk credential or device exposure reported ({', '.join(matched_high)}). "
                "Account credentials or card numbers require urgent containment."
            )

        elif cat_set.intersection(cls.MODERATE_CATEGORIES):
            severity = ExposureSeverity.MODERATE
            matched_mod = list(cat_set.intersection(cls.MODERATE_CATEGORIES))
            triggered_rules.append(f"RULE-EXP-MOD-{matched_mod[0].upper()}")
            explanation_parts.append(
                f"Identity information or completed transfer reported ({', '.join(matched_mod)}). "
                "Requires identity protection monitoring and formal reporting."
            )

        elif cat_set.intersection(cls.LOW_CATEGORIES):
            severity = ExposureSeverity.LOW
            triggered_rules.append("RULE-EXP-LOW-BASIC")
            explanation_parts.append(
                "Basic contact information entered or link clicked without financial credential exposure."
            )

        elif ExposureCategory.UNSURE_EXPOSURE.value in cat_set:
            severity = ExposureSeverity.UNKNOWN
            triggered_rules.append("RULE-EXP-UNK-UNCERTAIN")
            explanation_parts.append(
                "Citizen expressed uncertainty regarding what specific data was submitted."
            )
            missing_info.append("Check account statements to confirm if card or login data was exposed.")

        # -------------------------------------------------------------
        # 2. Evaluate Recovery Urgency
        # -------------------------------------------------------------
        urgency = RecoveryUrgency.ROUTINE

        if severity == ExposureSeverity.CRITICAL or observed_unauthorized:
            urgency = RecoveryUrgency.IMMEDIATE
            triggered_rules.append("RULE-URG-IMMEDIATE-CRITICAL")
        elif severity == ExposureSeverity.HIGH:
            # Card details recent -> IMMEDIATE, otherwise URGENT
            if ExposureCategory.ENTERED_CARD_DETAILS.value in cat_set and incident_timing in ("just_now", "within_last_hour"):
                urgency = RecoveryUrgency.IMMEDIATE
                triggered_rules.append("RULE-URG-IMMEDIATE-RECENT-CARD")
            else:
                urgency = RecoveryUrgency.URGENT
                triggered_rules.append("RULE-URG-URGENT-HIGH")
        elif severity == ExposureSeverity.UNKNOWN:
            urgency = RecoveryUrgency.URGENT
            triggered_rules.append("RULE-URG-URGENT-UNKNOWN")
        elif severity == ExposureSeverity.MODERATE:
            urgency = RecoveryUrgency.ROUTINE
            triggered_rules.append("RULE-URG-ROUTINE-MODERATE")
        else:
            urgency = RecoveryUrgency.ROUTINE
            triggered_rules.append("RULE-URG-ROUTINE-PREVENTIVE")

        # -------------------------------------------------------------
        # 3. Non-Downgrading Guarantee & Context Checks
        # -------------------------------------------------------------
        if (ml_risk_level == "low" or hostname_status == "verified_hostname") and severity in (ExposureSeverity.CRITICAL, ExposureSeverity.HIGH):
            triggered_rules.append("RULE-OVERRIDE-COMPROMISE-PRECEDENCE")
            explanation_parts.append(
                "NOTE: Even though the evaluated URL had a low machine-learning risk score or matched a registry hostname, "
                "the severity remains high/critical because sensitive credentials or authentication codes were reportedly shared."
            )

        # -------------------------------------------------------------
        # 4. Immediate Action Recommendation
        # -------------------------------------------------------------
        if urgency == RecoveryUrgency.IMMEDIATE:
            if ExposureCategory.SHARED_OTP_CODE.value in cat_set and not is_banking_context:
                rec_action = (
                    "Immediately contact your mobile telecom operator to freeze SIM porting and lock your mobile number, "
                    "then notify your bank as a precaution."
                )
            else:
                rec_action = (
                    "Immediately contact your bank's 24/7 card operations center using the official number on your card "
                    "to freeze payment cards and block outgoing transfers."
                )
        elif urgency == RecoveryUrgency.URGENT:
            rec_action = (
                "Change account passwords from a separate trusted device, revoke active sessions, and monitor account statements."
            )
        else:
            rec_action = (
                "Do not interact with the message, verify legitimate government notices via GIC 1919 or Post Offices, and delete the message."
            )

        tx_type_enum = TransactionType.UNKNOWN
        try:
            if transaction_type:
                tx_type_enum = TransactionType(str(transaction_type).lower())
        except Exception:
            tx_type_enum = TransactionType.UNKNOWN

        return ExposureAssessmentResponse(
            exposure_categories=list(cat_set),
            exposure_severity=severity,
            recovery_urgency=urgency,
            transaction_type=tx_type_enum,
            triggered_rules=triggered_rules,
            explanation=" ".join(explanation_parts),
            missing_information=missing_info,
            recommended_immediate_action=rec_action,
        )
