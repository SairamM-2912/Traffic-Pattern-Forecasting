"""
TrafficSense AI - ML & Traffic Forecasting Schemas
Defines request and response models for model training, registry, and forecasting inference.
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class TrainRequest(BaseModel):
    force_regenerate: bool = Field(False, description="Whether to regenerate the dataset from scratch")


class TrainingStatusResponse(BaseModel):
    status: str = Field(..., description="Training status: idle, running, completed, failed")
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    progress_pct: int = 0
    current_step: str = ""
    logs: List[Dict[str, Any]] = []
    error: Optional[str] = None
    results: Optional[Dict[str, Any]] = None


class ModelSummary(BaseModel):
    model_id: str
    model_type: str
    model_subtype: Optional[str] = None
    camera_id: Optional[str] = None
    junction: Optional[str] = None
    direction: Optional[str] = None
    registered_at: Optional[str] = None
    trained_at: Optional[str] = None
    train_duration_s: Optional[float] = None
    train_metrics: Optional[Dict[str, Any]] = None
    val_metrics: Optional[Dict[str, Any]] = None
    test_metrics: Optional[Dict[str, Any]] = None
    limitation: Optional[str] = None
    supported_horizons: Optional[List[str]] = None


class ModelListResponse(BaseModel):
    total_models: int
    models: List[ModelSummary]
    best_model_id: Optional[str] = None


class ModelPerformanceResponse(BaseModel):
    total_models: int
    models: List[ModelSummary]
    best_model: Optional[ModelSummary] = None


class PredictRequest(BaseModel):
    junction: str = Field("Alankar Chowk", description="Target junction name")
    camera_id: str = Field("CAM_ALANKAR_01", description="Target camera identifier")
    direction: str = Field("Northbound", description="Directional corridor")
    horizon: str = Field("15m", description="Forecasting horizon: 15m, 30m, 1h, 24h")
    model_id: Optional[str] = Field(None, description="Optional specific model ID to use")
    model_type: Optional[str] = Field(None, description="Optional model family: xgboost, lightgbm, arima, baseline")
    vehicle_category: Optional[str] = Field(None, description="Target specific vehicle category or total_vehicles")


class HistoricalPoint(BaseModel):
    timestamp: str
    value: Optional[float] = None
    is_synthetic: bool = False


class PredictResponse(BaseModel):
    supported: bool
    junction: str
    camera_id: str
    direction: str
    horizon: str
    steps: int
    interval_minutes: int
    target: str
    model_used: str
    model_type: str
    model_trained_at: Optional[str] = None
    model_val_metrics: Optional[Dict[str, Any]] = None
    model_test_metrics: Optional[Dict[str, Any]] = None
    last_observed_value: Optional[float] = None
    last_observed_timestamp: Optional[str] = None
    forecast_timestamps: List[str] = []
    forecast_values: List[float] = []
    forecast_values_int: List[int] = []
    historical_context: List[HistoricalPoint] = []
    disclaimer: str
    generated_at: str
    error: Optional[str] = None


class HorizonItem(BaseModel):
    horizon: str
    steps: int
    interval_minutes: int
    supported: bool
    reason: Optional[str] = None


class AvailableHorizonsResponse(BaseModel):
    total_observations: int
    horizons: List[HorizonItem]


class CompareModelsResponse(BaseModel):
    camera_id: str
    junction: str
    direction: str
    models: List[ModelSummary]
    best_model_id: Optional[str] = None
    best_model_type: Optional[str] = None
    note: Optional[str] = None
