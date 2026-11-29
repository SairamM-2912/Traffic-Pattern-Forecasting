import sys
import os
from pathlib import Path

# Ensure workspace root and backend root are in sys.path
_app_dir = Path(__file__).resolve().parent
_backend_dir = _app_dir.parent
_workspace_root = _backend_dir.parent
for _p in [str(_workspace_root), str(_backend_dir)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.router import api_router
from app.api.v1.endpoints import datasets, analytics, forecast, ml, evaluation, congestion, alerts, map as traffic_map
from app.api.v1.endpoints.health import get_system_health
from app.schemas.health import HealthResponse
from app.db.init_db import init_db


def create_application() -> FastAPI:
    """
    Factory function for FastAPI application instance.
    Configures middleware, OpenAPI metadata, and routes.
    """
    application = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description=settings.DESCRIPTION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # Configure CORS for local development & cross-origin frontend consumption
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.BACKEND_CORS_ORIGINS if settings.ENVIRONMENT == "production" else ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Security Headers Middleware
    @application.middleware("http")
    async def add_security_headers(request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        if settings.ENVIRONMENT == "production":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response

    # Initialize relational database schemas & seed metadata
    try:
        init_db()
    except Exception as exc:
        pass

    # 1. Direct GET /api/health required by spec
    @application.get(
        "/api/health",
        response_model=HealthResponse,
        summary="API Health Endpoint",
        tags=["System Diagnostics"],
    )
    def direct_api_health() -> HealthResponse:
        return get_system_health()

    # 2. Versioned API routes under /api/v1 (e.g. /api/v1/health, /api/v1/traffic, etc.)
    application.include_router(api_router, prefix=settings.API_V1_STR)

    # 3. Direct /api/datasets routes required by Phase 2 spec
    application.include_router(datasets.router, prefix="/api/datasets", tags=["Dataset Management"])

    # 4. Direct /api/analytics routes required by Phase 3 spec
    application.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics & EDA"])

    # 5. Direct /api/forecast routes required by Phase 4 spec
    application.include_router(forecast.router, prefix="/api/forecast", tags=["Forecasting"])

    # 6. Direct /api/ml routes required by Phase 4 spec
    application.include_router(ml.router, prefix="/api/ml", tags=["Machine Learning"])

    # 7. Direct /api/evaluation routes required by Phase 5 spec
    application.include_router(evaluation.router, prefix="/api/evaluation", tags=["Forecast Evaluation"])

    # 8. Direct /api/congestion routes required by Phase 5 spec
    application.include_router(congestion.router, prefix="/api/congestion", tags=["Congestion Intelligence"])

    # 9. Direct /api/alerts routes required by Phase 5 spec
    application.include_router(alerts.router, prefix="/api/alerts", tags=["Smart Alerts"])

    # 10. Direct /api/map routes required by Phase 5 spec
    application.include_router(traffic_map.router, prefix="/api/map", tags=["Traffic Map"])

    # Root welcome info
    @application.get("/", tags=["System Diagnostics"])
    def root():
        return {
            "name": settings.PROJECT_NAME,
            "version": settings.VERSION,
            "status": "online",
            "health_endpoint": "/api/health",
            "docs_url": "/docs",
        }

    return application


app = create_application()
