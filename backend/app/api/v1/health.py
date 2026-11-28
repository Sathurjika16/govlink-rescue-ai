"""
Health Check API Endpoints
"""
from fastapi import APIRouter
from datetime import datetime, timezone
from app.schemas.health import HealthResponse
from app.core.config import settings

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="Service Health Check")
def get_health() -> HealthResponse:
    """
    Returns the operational status of the GovLink Rescue AI backend.
    Used by load balancers, container orchestrators, and frontend clients.
    """
    return HealthResponse(
        status="healthy",
        service=settings.PROJECT_NAME,
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        timestamp=datetime.now(timezone.utc),
    )
