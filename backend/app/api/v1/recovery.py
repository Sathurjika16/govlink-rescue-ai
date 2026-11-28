"""
FastAPI Router for Phase 4: Citizen Exposure Assessment & Agentic Recovery Engine
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Endpoints:
- POST /api/v1/recovery/sessions: Create temporary recovery session
- GET /api/v1/recovery/sessions/{session_id}: Retrieve recovery state
- POST /api/v1/recovery/sessions/{session_id}/assessment: Submit exposure answers & generate plan
- POST /api/v1/recovery/sessions/{session_id}/feedback: Submit task feedback & trigger replanning
- DELETE /api/v1/recovery/sessions/{session_id}: Purge temporary session
- GET /api/v1/recovery/status: Health & readiness of playbooks and agent engine
"""
import logging
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, status, Path

from app.schemas.recovery import (
    SessionCreateRequest,
    ExposureAssessmentRequest,
    TaskFeedbackRequest,
    AgentSessionResponse,
    RecoveryStatusResponse,
)
from app.services.recovery_session_service import get_recovery_session_service
from app.services.recovery_playbook_service import get_recovery_playbook_service
from app.services.official_registry import get_official_registry_service
from app.services.phishing_service import get_phishing_service
from app.agent.recovery_agent import get_recovery_agent

logger = logging.getLogger("govlink.recovery_api")

router = APIRouter(prefix="/recovery", tags=["recovery"])


@router.post(
    "/sessions",
    response_model=AgentSessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a Temporary Citizen Recovery Session",
    description="Initializes a new incident recovery session. Can be initiated with a scanned URL or directly without a URL.",
)
async def create_recovery_session(request: SessionCreateRequest):
    agent = get_recovery_agent()
    session_service = get_recovery_session_service()
    
    try:
        state = agent.initialize_session(request)
        session_service.create_session(state)
        return AgentSessionResponse(**state.model_dump())
    except Exception as e:
        logger.error("Failed to create recovery session: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to initialize recovery session.",
        )


@router.get(
    "/sessions/{session_id}",
    response_model=AgentSessionResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Recovery Session State",
    description="Retrieves the current state, active tasks, decision trace, and plan version for an active session.",
)
async def get_recovery_session(
    session_id: str = Path(..., description="UUID of the active recovery session."),
):
    session_service = get_recovery_session_service()
    state = session_service.get_session(session_id)
    if not state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Recovery session '{session_id}' was not found or has expired.",
        )
    return AgentSessionResponse(**state.model_dump())


@router.post(
    "/sessions/{session_id}/assessment",
    response_model=AgentSessionResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit Exposure Assessment & Generate Recovery Plan",
    description="Submits structured exposure categories, calculates severity and urgency, and compiles prioritized tasks.",
)
async def submit_exposure_assessment(
    request: ExposureAssessmentRequest,
    session_id: str = Path(..., description="UUID of the active recovery session."),
):
    session_service = get_recovery_session_service()
    state = session_service.get_session(session_id)
    if not state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Recovery session '{session_id}' was not found or has expired.",
        )

    agent = get_recovery_agent()
    try:
        updated_state = agent.assess_incident(state, request)
        session_service.save_session(updated_state)
        return AgentSessionResponse(**updated_state.model_dump())
    except Exception as e:
        logger.error("Error assessing exposure for session %s: %s", session_id, e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to assess incident exposure.",
        )


@router.post(
    "/sessions/{session_id}/feedback",
    response_model=AgentSessionResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit Task Feedback & Trigger Replanning",
    description="Allows citizen to report task completion, blocked status, or newly discovered exposure/loss.",
)
async def submit_task_feedback(
    request: TaskFeedbackRequest,
    session_id: str = Path(..., description="UUID of the active recovery session."),
):
    session_service = get_recovery_session_service()
    state = session_service.get_session(session_id)
    if not state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Recovery session '{session_id}' was not found or has expired.",
        )

    # Validate optimistic concurrency / state freshness if expected_plan_version is provided
    if request.expected_plan_version is not None and request.expected_plan_version != state.plan_version:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Stale state version: submitted feedback was based on plan version {request.expected_plan_version}, "
                f"but current active plan version is {state.plan_version}. Please refresh the plan before submitting."
            ),
        )

    # Validate task ID exists in current plan
    task_ids = {t.task_id for t in state.recovery_tasks}
    if request.task_id not in task_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task '{request.task_id}' is not in the active recovery plan.",
        )

    agent = get_recovery_agent()
    try:
        updated_state = agent.process_feedback(state, request)
        session_service.save_session(updated_state)
        return AgentSessionResponse(**updated_state.model_dump())
    except Exception as e:
        logger.error("Error processing feedback for session %s: %s", session_id, e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process task feedback.",
        )


@router.delete(
    "/sessions/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete / Reset Temporary Session Data",
    description="Permanently removes the temporary recovery session from in-memory storage.",
)
async def delete_recovery_session(
    session_id: str = Path(..., description="UUID of the recovery session to delete."),
):
    session_service = get_recovery_session_service()
    deleted = session_service.delete_session(session_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Recovery session '{session_id}' was not found.",
        )
    return None


@router.get(
    "/status",
    response_model=RecoveryStatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Recovery Engine Status & Playbook Readiness",
    description="Reports the operational readiness of the recovery knowledge base and agent engine without exposing session data.",
)
async def get_recovery_status():
    pb_service = get_recovery_playbook_service()
    session_service = get_recovery_session_service()
    reg_service = get_official_registry_service()
    phish_service = get_phishing_service()

    pb_status = pb_service.get_status()
    is_ready = pb_service.is_ready

    return RecoveryStatusResponse(
        ready=is_ready,
        status="ready" if is_ready else "playbooks_unavailable",
        active_playbooks_count=pb_status.get("total_playbooks", 0),
        active_sessions_count=session_service.count_active_sessions(),
        registry_ready=reg_service.is_ready,
        ml_model_ready=phish_service.is_ready,
    )
