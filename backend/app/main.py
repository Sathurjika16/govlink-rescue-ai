"""
GovLink Rescue AI - FastAPI Application Entry Point
Team TriNex | InnovaX Agentic AI Competition
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.health import router as health_router
from app.api.v1.scan import router as scan_router
from app.api.v1.recovery import router as recovery_router
from app.services.phishing_service import get_phishing_service
from app.services.official_registry import get_official_registry_service
from app.services.recovery_playbook_service import get_recovery_playbook_service

logger = logging.getLogger("govlink.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Pre-warms the machine learning model and official services registry once at startup.
    """
    logger.info("Initializing GovLink Rescue AI backend services...")
    
    # 1. Pre-warm ML model
    ml_service = get_phishing_service()
    if ml_service.is_ready:
        logger.info("Phishing detection model pre-warmed and ready.")
    else:
        logger.warning("Phishing detection model failed to pre-warm; will retry on demand.")

    # 2. Pre-warm Official Government Services Registry
    reg_service = get_official_registry_service()
    if reg_service.is_ready:
        logger.info(
            "Official registry pre-warmed: %d services indexed.",
            len(reg_service.get_all_services()),
        )
    else:
        logger.warning("Official registry failed to load; will report unavailable status.")

    # 3. Pre-warm Recovery Playbooks Knowledge Base
    pb_service = get_recovery_playbook_service()
    if pb_service.is_ready:
        logger.info(
            "Recovery playbooks pre-warmed: %d playbooks indexed.",
            len(pb_service.get_all_playbooks()),
        )
    else:
        logger.warning("Recovery playbooks failed to load; will report unavailable status.")

    yield
    logger.info("Shutting down GovLink Rescue AI backend services...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Agentic AI platform detecting Sri Lankan government impersonation scams and guiding citizen recovery.",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS Middleware for cross-origin frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Sanitizes validation error responses to ensure raw user URLs, tokens,
    or sensitive query parameters are NEVER echoed back in error responses.
    """
    sanitized_errors = []
    for err in exc.errors():
        sanitized_errors.append({
            "type": err.get("type"),
            "loc": err.get("loc"),
            "msg": err.get("msg"),
        })
    return JSONResponse(
        status_code=422,
        content={"detail": sanitized_errors},
    )


# Register API v1 Routers
app.include_router(health_router, prefix=settings.API_V1_STR)
app.include_router(scan_router, prefix=settings.API_V1_STR)
app.include_router(recovery_router, prefix=settings.API_V1_STR)

# Convenience root health check
app.include_router(health_router, prefix="")


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Welcome to GovLink Rescue AI API",
        "documentation": "/docs",
        "health_check": f"{settings.API_V1_STR}/health",
        "scan_endpoint": f"{settings.API_V1_STR}/scan-url",
        "model_readiness": f"{settings.API_V1_STR}/scan-url/readiness",
        "registry_services": f"{settings.API_V1_STR}/registry/services",
        "registry_status": f"{settings.API_V1_STR}/registry/status",
        "version": settings.VERSION,
    }
