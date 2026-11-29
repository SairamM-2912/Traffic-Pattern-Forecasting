"""
TrafficSense AI - Forecast Evaluation Endpoints
Exposes out-of-sample prediction error metrics, reliability scores, and residual analyses.
"""
from typing import Optional, List
from fastapi import APIRouter, Query

from ml.evaluation_service import evaluation_service
from app.schemas.phase5 import (
    EvaluationSummary,
    ResidualSummary,
    JunctionEvaluationItem,
    HorizonEvaluationResponse,
    ErrorAnalysisResponse,
)

router = APIRouter()


@router.get("/summary", response_model=EvaluationSummary, summary="Get Overall Forecast Evaluation Summary")
def get_evaluation_summary(
    camera_id: str = Query("CAM_ALANKAR_01", description="Camera identifier"),
    junction: str = Query("Alankar Chowk", description="Junction name"),
    direction: str = Query("Northbound", description="Corridor flow direction"),
) -> EvaluationSummary:
    return evaluation_service.get_evaluation_summary(
        camera_id=camera_id,
        junction=junction,
        direction=direction,
    )


@router.get("/errors", response_model=ErrorAnalysisResponse, summary="Get Error Distribution and Weekday/Weekend Splits")
def get_error_distribution(
    camera_id: str = Query("CAM_ALANKAR_01", description="Camera identifier"),
    junction: str = Query("Alankar Chowk", description="Junction name"),
    direction: str = Query("Northbound", description="Corridor flow direction"),
) -> ErrorAnalysisResponse:
    return evaluation_service.get_error_distribution(
        camera_id=camera_id,
        junction=junction,
        direction=direction,
    )


@router.get("/by-junction", response_model=List[JunctionEvaluationItem], summary="Compare Forecast Performance by Junction")
def get_by_junction() -> List[JunctionEvaluationItem]:
    return evaluation_service.get_by_junction_performance()


@router.get("/by-horizon", response_model=HorizonEvaluationResponse, summary="Evaluate Accuracy Decay across Forecasting Horizons")
def get_by_horizon() -> HorizonEvaluationResponse:
    return evaluation_service.get_by_horizon_performance()


@router.get("/residuals", response_model=ResidualSummary, summary="Get Residual Distribution and Under/Overprediction Rates")
def get_residuals(
    camera_id: str = Query("CAM_ALANKAR_01", description="Camera identifier"),
    junction: str = Query("Alankar Chowk", description="Junction name"),
    direction: str = Query("Northbound", description="Corridor flow direction"),
) -> ResidualSummary:
    return evaluation_service.get_residual_analysis(
        camera_id=camera_id,
        junction=junction,
        direction=direction,
    )
