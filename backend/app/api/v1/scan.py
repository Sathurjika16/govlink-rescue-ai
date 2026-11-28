"""
FastAPI Router for URL Phishing Scanner & Evidence-Based Verification
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition
"""
import logging
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException, status, Depends

from app.schemas.scan import (
    URLScanRequest,
    URLScanResponse,
    ModelReadinessResponse,
    RegistryStatusResponse,
    OfficialVerificationResponse,
    CombinedAssessmentResponse,
)
from app.services.phishing_service import (
    PhishingPredictionService,
    get_phishing_service,
    ModelNotReadyError,
)
from app.services.official_registry import (
    OfficialRegistryService,
    get_official_registry_service,
)
from app.services.service_verification import (
    ServiceVerificationService,
    get_service_verification_service,
)
from app.services.assessment_service import CombinedAssessmentService

logger = logging.getLogger("govlink.api.scan")

router = APIRouter(tags=["Scanner & Verification"])


@router.post(
    "/scan-url",
    response_model=URLScanResponse,
    status_code=status.HTTP_200_OK,
    summary="Scan URL with Machine Learning and Official Registry Verification",
    description="""
    Performs dual-engine evaluation of a submitted URL:
    
    1. **Machine Learning Risk Prediction**: Evaluates 18 pre-visit lexical features using a 150-tree Random Forest classifier.
    2. **Official Registry Verification**: Matches the normalized hostname against verified Sri Lankan government services and checks optional claim/procedure alignment.
    3. **Combined Assessment**: Produces an explainable citizen guidance verdict without overriding the ML probability score.
    
    **Security Guarantee**: Never visits or executes content from submitted URLs.
    """,
    responses={
        200: {"description": "URL evaluated successfully with ML prediction, official registry evidence, and combined verdict."},
        400: {"description": "Invalid URL format or unsupported scheme."},
        422: {"description": "Input validation failure (empty, malformed, or oversized)."},
        503: {"description": "Phishing detection model is currently unavailable."},
    },
)
def scan_url(
    payload: URLScanRequest,
    ml_service: PhishingPredictionService = Depends(get_phishing_service),
    verification_service: ServiceVerificationService = Depends(get_service_verification_service),
) -> URLScanResponse:
    """
    Scans a submitted URL, cross-checks official registry evidence, and generates combined guidance.
    """
    if not ml_service.is_ready:
        logger.warning("Scan requested but phishing model service is not ready.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Phishing detection model is currently unavailable. Please verify model artifacts.",
        )

    try:
        # 1. Run Machine Learning Phishing Prediction (100% offline)
        ml_result = ml_service.scan_url(payload.url)

        # 2. Run Official Registry & Claim Verification (100% offline)
        verif_result = verification_service.verify(
            url=payload.url,
            claimed_service=payload.claimed_service,
            claimed_organisation=payload.claimed_organisation,
            claimed_payment_method=payload.claimed_payment_method,
        )

        # 3. Generate Deterministic Combined Assessment
        assessment = CombinedAssessmentService.assess(ml_result, verif_result)

        # 4. Assemble response maintaining full backward compatibility
        return URLScanResponse(
            hostname=ml_result["hostname"],
            phishing_probability=ml_result["phishing_probability"],
            risk_level=ml_result["risk_level"],
            prediction=ml_result["prediction"],
            model_name=ml_result["model_name"],
            model_version=ml_result["model_version"],
            risk_indicators=ml_result.get("risk_indicators", []),
            verification_status=verif_result["verification_status"],
            official_verification=OfficialVerificationResponse(**verif_result),
            combined_assessment=CombinedAssessmentResponse(**assessment),
            recommended_action=assessment["recommended_action"],
            disclaimer=ml_result.get(
                "disclaimer",
                "ML risk estimates and registry verification do not guarantee website or transaction safety.",
            ),
        )
    except ModelNotReadyError as e:
        logger.error("Model readiness error during scan: %s", e)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Phishing detection model is not ready.",
        )
    except ValueError as e:
        logger.warning("Value error during scan: %s", e)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to process the submitted URL structure.",
        )
    except Exception as e:
        logger.error("Unexpected error during URL scan: %s", type(e).__name__)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while evaluating the URL. Please try again.",
        )


@router.post(
    "/verify-service",
    response_model=OfficialVerificationResponse,
    status_code=status.HTTP_200_OK,
    summary="Official Registry Verification Only",
    description="Cross-checks a submitted URL and optional service claim directly against official government registry records.",
)
def verify_service_only(
    payload: URLScanRequest,
    verification_service: ServiceVerificationService = Depends(get_service_verification_service),
) -> OfficialVerificationResponse:
    """
    Executes official registry verification independently of machine learning inference.
    """
    result = verification_service.verify(
        url=payload.url,
        claimed_service=payload.claimed_service,
        claimed_organisation=payload.claimed_organisation,
        claimed_payment_method=payload.claimed_payment_method,
    )
    return OfficialVerificationResponse(**result)


@router.get(
    "/registry/services",
    summary="List Supported Official Government Services",
    description="Returns the list of officially verified Sri Lankan government services and payment methods for UI claim selection.",
)
def list_official_services(
    registry: OfficialRegistryService = Depends(get_official_registry_service),
) -> List[Dict[str, Any]]:
    """
    Returns official government services available for citizen claim verification.
    """
    services = registry.get_all_services()
    return [
        {
            "service_id": s.service_id,
            "service_name": s.service_name,
            "organisation": s.organisation,
            "category": s.category,
            "description": s.description,
            "verified_hostnames": s.verified_hostnames,
            "supported_payment_methods": s.supported_payment_methods,
            "official_contact_channels": s.official_contact_channels.model_dump(),
            "limitations": s.limitations,
        }
        for s in services
    ]


@router.get(
    "/registry/status",
    response_model=RegistryStatusResponse,
    summary="Official Registry Status Probe",
    description="Reports the operational status, version, and record count of the official services registry.",
)
def get_registry_status(
    registry: OfficialRegistryService = Depends(get_official_registry_service),
) -> RegistryStatusResponse:
    """
    Reports registry loading and audit readiness.
    """
    status_info = registry.get_status()
    return RegistryStatusResponse(**status_info)


@router.get(
    "/scan-url/readiness",
    response_model=ModelReadinessResponse,
    summary="Model Readiness Probe",
    description="Checks whether the machine learning model artifact is loaded into RAM and ready for inference.",
)
def get_model_readiness(
    service: PhishingPredictionService = Depends(get_phishing_service),
) -> ModelReadinessResponse:
    """
    Reports machine learning model loading and readiness status separately from general API health.
    """
    status_info = service.get_status()
    if not status_info.get("ready", False):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=status_info,
        )
    return ModelReadinessResponse(**status_info)
