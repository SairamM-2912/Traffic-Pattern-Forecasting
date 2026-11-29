"""
TrafficSense AI - Traffic Forecasting Endpoints
Exposes multi-horizon inference, model comparisons, and horizon diagnostics.
"""
import logging
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.ml import (
    PredictRequest,
    PredictResponse,
    AvailableHorizonsResponse,
    CompareModelsResponse,
    ModelSummary,
)
from app.schemas.phase5 import (
    ForecastTimelineResponse,
    JunctionForecastComparisonResponse,
    ForecastHeatmapResponse,
)
from ml.forecasting_engine import forecasting_engine
from ml.forecast_viz_service import forecast_viz_service
from ml.model_registry import model_registry

logger = logging.getLogger("trafficsense.api.forecast")
router = APIRouter()


@router.get("/status", summary="Forecasting Pipeline Health & Status")
def get_forecast_pipeline_status() -> Dict[str, Any]:
    """Status endpoint reporting active registered models and inference readiness."""
    models = model_registry.list_models()
    best = model_registry.get_best_model()
    return {
        "status": "ready" if len(models) > 0 else "unloaded",
        "description": "Multi-Horizon Traffic Forecasting Engine",
        "models_registered_count": len(models),
        "best_model_id": best.get("model_id") if best else None,
        "best_model_test_mae": best.get("test_metrics", {}).get("mae") if best else None,
        "supported_horizons": ["15m", "30m", "1h", "24h"],
    }


@router.post("/predict", response_model=PredictResponse, summary="Generate future traffic volume forecast")
def predict_traffic(req: PredictRequest) -> PredictResponse:
    """
    Produces multi-horizon vehicle volume predictions using the best or requested validated model.
    Returns predicted timestamps, counts, model metadata, and recent historical context.
    """
    res = forecasting_engine.predict(
        junction=req.junction,
        camera_id=req.camera_id,
        direction=req.direction,
        horizon=req.horizon,
        model_type=req.model_type,
        vehicle_category=req.vehicle_category,
    )

    if not res.get("supported", True) and "error" in res:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=res["error"],
        )

    return PredictResponse(**res)


@router.get("/available-horizons", response_model=AvailableHorizonsResponse, summary="List supported forecast horizons")
def get_available_horizons(
    camera_id: Optional[str] = Query(None, description="Optional camera ID filter"),
    junction: Optional[str] = Query(None, description="Optional junction filter"),
) -> AvailableHorizonsResponse:
    """Returns supported forecasting horizons and diagnoses any data sufficiency constraints."""
    data = forecasting_engine.get_available_horizons(camera_id=camera_id, junction=junction)
    return AvailableHorizonsResponse(**data)


@router.get("/compare", response_model=CompareModelsResponse, summary="Compare all trained models for a corridor")
def compare_models(
    camera_id: str = Query("CAM_ALANKAR_01", description="Camera identifier"),
    junction: str = Query("Alankar Chowk", description="Junction name"),
    direction: str = Query("Northbound", description="Directional flow"),
) -> CompareModelsResponse:
    """Ranks all models trained on this camera series by test MAE, showing comparative metrics."""
    data = forecasting_engine.compare_models(
        camera_id=camera_id,
        junction=junction,
        direction=direction,
    )
    # Cast models list to ModelSummary
    summaries = [ModelSummary(**m) for m in data.get("models", [])]
    return CompareModelsResponse(
        camera_id=data["camera_id"],
        junction=data["junction"],
        direction=data["direction"],
        models=summaries,
        best_model_id=data.get("best_model_id"),
        best_model_type=data.get("best_model_type"),
        note=data.get("note"),
    )


@router.get("/history", summary="Get recent forecast generation history")
def get_forecast_history(
    camera_id: Optional[str] = Query(None, description="Filter by camera ID"),
    limit: int = Query(20, ge=1, le=100, description="Max history records"),
) -> Dict[str, Any]:
    """Returns sample recent predictions for the target camera or junction."""
    # Generate on-demand forecast for the latest period as historical reference
    res = forecasting_engine.predict(
        junction="Alankar Chowk",
        camera_id=camera_id or "CAM_ALANKAR_01",
        direction="Northbound",
        horizon="1h",
    )
    return {
        "camera_id": camera_id or "CAM_ALANKAR_01",
        "reference_forecast": res,
    }


@router.get("/timeline", response_model=ForecastTimelineResponse, summary="Get Continuous Forecast Timeline with Thresholds Overlay")
def get_forecast_timeline(
    junction: str = Query("Alankar Chowk", description="Junction name"),
    camera_id: str = Query("CAM_ALANKAR_01", description="Camera identifier"),
    direction: str = Query("Northbound", description="Corridor flow direction"),
    horizon: str = Query("1h", description="Forecast horizon"),
) -> ForecastTimelineResponse:
    return forecast_viz_service.get_forecast_timeline(
        junction=junction,
        camera_id=camera_id,
        direction=direction,
        horizon=horizon,
    )


@router.get("/junction-comparison", response_model=JunctionForecastComparisonResponse, summary="Compare Forecast Volumes across Junctions")
def get_junction_comparison(
    horizon: str = Query("1h", description="Forecasting horizon window")
) -> JunctionForecastComparisonResponse:
    return forecast_viz_service.get_junction_comparison(horizon=horizon)


@router.get("/heatmap", response_model=ForecastHeatmapResponse, summary="Get Junction x Time Interval Predictive Heatmap")
def get_forecast_heatmap(
    horizon: str = Query("1h", description="Forecasting horizon window")
) -> ForecastHeatmapResponse:
    return forecast_viz_service.get_forecast_heatmap(horizon=horizon)

