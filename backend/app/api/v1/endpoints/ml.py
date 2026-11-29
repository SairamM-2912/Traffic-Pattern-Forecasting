"""
TrafficSense AI - Machine Learning Engine Endpoints
Exposes model registry, performance reports, and asynchronous training controls.
"""
import json
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.ml import (
    TrainRequest,
    TrainingStatusResponse,
    ModelSummary,
    ModelListResponse,
    ModelPerformanceResponse,
)
from ml.model_registry import model_registry
from ml.training_orchestrator import run_training_pipeline, get_training_state, REPORTS_DIR

logger = logging.getLogger("trafficsense.api.ml")
router = APIRouter()


@router.get("/models", response_model=ModelListResponse, summary="List all registered forecasting models")
def list_models(
    model_type: Optional[str] = Query(None, description="Filter by model type: baseline, arima, xgboost, lightgbm")
) -> ModelListResponse:
    """Lists all trained model artifacts registered in the model registry."""
    raw_models = model_registry.list_models()
    if model_type:
        raw_models = [m for m in raw_models if m.get("model_type") == model_type]

    best = model_registry.get_best_model()
    best_id = best.get("model_id") if best else None

    # Cast to schema
    summaries = [ModelSummary(**m) for m in raw_models]
    return ModelListResponse(
        total_models=len(summaries),
        models=summaries,
        best_model_id=best_id,
    )


@router.get("/models/performance", response_model=ModelPerformanceResponse, summary="Compare model performance metrics")
def get_model_performance(
    junction: Optional[str] = Query(None, description="Filter by junction"),
    camera_id: Optional[str] = Query(None, description="Filter by camera ID"),
) -> ModelPerformanceResponse:
    """Returns test and validation metrics (MAE, RMSE, WAPE, R²) for all registered models."""
    raw_models = model_registry.list_models()
    if junction:
        raw_models = [m for m in raw_models if m.get("junction") == junction]
    if camera_id:
        raw_models = [m for m in raw_models if m.get("camera_id") == camera_id]

    best_raw = model_registry.get_best_model()
    best_model = ModelSummary(**best_raw) if best_raw else None

    summaries = [ModelSummary(**m) for m in raw_models]
    return ModelPerformanceResponse(
        total_models=len(summaries),
        models=summaries,
        best_model=best_model,
    )


@router.get("/models/{model_id}", response_model=ModelSummary, summary="Get details for a specific model")
def get_model_details(model_id: str) -> ModelSummary:
    """Retrieves metadata and validation metrics for a specific model ID."""
    meta = model_registry.load_model_metadata(model_id)
    if not meta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Model '{model_id}' not found in registry. Has the training pipeline been executed?",
        )
    safe = {k: v for k, v in meta.items() if k != "artifact_path"}
    return ModelSummary(**safe)


@router.post("/train", response_model=TrainingStatusResponse, summary="Trigger background ML model training")
def start_training(req: TrainRequest = TrainRequest()) -> TrainingStatusResponse:
    """
    Launches the training pipeline asynchronously in a background thread.
    Trains Baseline (Persistence, HistAvg), ARIMA, XGBoost, and LightGBM models.
    """
    started = run_training_pipeline(force_regenerate=req.force_regenerate)
    state = get_training_state()
    if not started and state["status"] == "running":
        return TrainingStatusResponse(**state)
    return TrainingStatusResponse(**state)


@router.get("/training/status", response_model=TrainingStatusResponse, summary="Check live training progress and logs")
def get_training_status() -> TrainingStatusResponse:
    """Polls the active or most recent training run status, logs, and progress percentage."""
    state = get_training_state()
    return TrainingStatusResponse(**state)


@router.get("/training/history", summary="Get historical training reports")
def get_training_history() -> Dict[str, Any]:
    """Retrieves the latest training report JSON containing split details and comparative errors."""
    report_file = REPORTS_DIR / "training_report.json"
    if not report_file.exists():
        return {
            "has_report": False,
            "message": "No training runs recorded yet. Use POST /api/ml/train to start.",
        }
    try:
        report = json.loads(report_file.read_text())
        return {"has_report": True, "report": report}
    except Exception as e:
        logger.error("Could not read training report: %s", e)
        raise HTTPException(status_code=500, detail=f"Failed to read training report: {e}")
