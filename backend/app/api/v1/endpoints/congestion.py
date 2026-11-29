"""
TrafficSense AI - Congestion Intelligence Endpoints
Exposes threshold management, live classification, and forecast congestion analytics.
"""
from typing import Optional, Dict, Any
from fastapi import APIRouter, Query, HTTPException

from ml.congestion_service import congestion_service
from app.schemas.phase5 import (
    ThresholdsResponse,
    CongestionForecastResponse,
)

router = APIRouter()


@router.get("/thresholds", response_model=ThresholdsResponse, summary="Get Active Congestion Thresholds")
def get_thresholds() -> ThresholdsResponse:
    return congestion_service.get_thresholds()


@router.post("/thresholds/recalculate", response_model=ThresholdsResponse, summary="Recalculate Thresholds from Historical Data")
def recalculate_thresholds() -> ThresholdsResponse:
    return congestion_service.recalculate_thresholds()


@router.get("/current", summary="Get Current Observed Congestion Status")
def get_current_congestion(
    junction: str = Query("Alankar Chowk", description="Junction name")
) -> Dict[str, Any]:
    threshold = congestion_service.get_threshold_for_junction(junction)
    # Use forecast engine latest observation
    from ml.forecasting_engine import forecasting_engine
    pred = forecasting_engine.predict(junction=junction, camera_id="CAM_ALANKAR_01", direction="Northbound", horizon="15m")
    latest_val = float(pred.get("last_observed_value") or 82.0)
    level, rank = congestion_service.classify_volume(latest_val, threshold)
    return {
        "junction": junction,
        "latest_volume": latest_val,
        "latest_timestamp": pred.get("last_observed_timestamp"),
        "congestion_level": level,
        "severity_rank": rank,
        "thresholds": threshold.model_dump(),
        "is_provisional": threshold.is_provisional,
    }


@router.get("/forecast", response_model=CongestionForecastResponse, summary="Analyze Predicted Congestion for a Corridor")
def get_congestion_forecast(
    junction: str = Query("Alankar Chowk", description="Junction name"),
    camera_id: str = Query("CAM_ALANKAR_01", description="Camera identifier"),
    direction: str = Query("Northbound", description="Corridor flow direction"),
    horizon: str = Query("1h", description="Forecasting horizon window"),
) -> CongestionForecastResponse:
    return congestion_service.analyze_forecast_congestion(
        junction=junction,
        camera_id=camera_id,
        direction=direction,
        horizon=horizon,
    )


@router.get("/junctions/{junction_id}", summary="Get Congestion Profile for a Specific Junction ID")
def get_junction_congestion_by_id(junction_id: str) -> Dict[str, Any]:
    junc_name = junction_id.replace("junc_", "").replace("_", " ").title()
    threshold = congestion_service.get_threshold_for_junction(junc_name)
    c_res = congestion_service.analyze_forecast_congestion(junction=junc_name, horizon="1h")
    return {
        "junction_id": junction_id,
        "junction_name": junc_name,
        "threshold": threshold.model_dump(),
        "analysis": c_res.model_dump(),
    }
