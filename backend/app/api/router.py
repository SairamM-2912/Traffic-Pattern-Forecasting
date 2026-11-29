from fastapi import APIRouter
from app.api.v1.endpoints import (
    health,
    traffic,
    forecast,
    datasets,
    analytics,
    ml,
    evaluation,
    congestion,
    alerts,
    map as traffic_map,
)

api_router = APIRouter()

# Register endpoint routers
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(traffic.router, prefix="/traffic", tags=["Traffic"])
api_router.include_router(forecast.router, prefix="/forecast", tags=["Forecasting"])
api_router.include_router(datasets.router, prefix="/datasets", tags=["Datasets"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics & EDA"])
api_router.include_router(ml.router, prefix="/ml", tags=["Machine Learning"])
api_router.include_router(evaluation.router, prefix="/evaluation", tags=["Forecast Evaluation"])
api_router.include_router(congestion.router, prefix="/congestion", tags=["Congestion Intelligence"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["Smart Alerts"])
api_router.include_router(traffic_map.router, prefix="/map", tags=["Traffic Map"])


