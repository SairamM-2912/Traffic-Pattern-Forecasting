"""
TrafficSense AI - Phase 5 Schemas
Defines request and response models for:
- Forecast Reliability & Error Analysis
- Congestion Intelligence & Thresholds
- Smart Alerts Management
- Forecast Visualization (Timeline, Comparison, Heatmap)
- Traffic Map Intelligence
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


# =============================================================================
# 1. Forecast Evaluation Schemas
# =============================================================================
class MetricBreakdown(BaseModel):
    mae: float
    rmse: float
    wape: float
    r2: float
    sample_size: int


class ResidualSummary(BaseModel):
    mean: float
    std: float
    median: float
    min: float
    max: float
    skewness: float
    underprediction_pct: float
    overprediction_pct: float
    exact_pct: float
    residual_samples: List[Dict[str, Any]] = []


class EvaluationSummary(BaseModel):
    overall_metrics: MetricBreakdown
    reliability_score: float = Field(..., description="Calculated 0-100 reliability score based on out-of-sample WAPE and error variance")
    reliability_label: str = Field(..., description="High, Moderate, Low, Provisional")
    best_model_id: str
    best_model_type: str
    evaluation_window: Dict[str, str]
    underprediction_count: int
    overprediction_count: int
    limitation_notice: str


class JunctionEvaluationItem(BaseModel):
    junction: str
    camera_id: str
    direction: str
    model_id: str
    model_type: str
    metrics: MetricBreakdown
    reliability_score: float
    reliability_label: str


class HorizonEvaluationItem(BaseModel):
    horizon: str
    steps: int
    mae: float
    rmse: float
    wape: float
    r2: float
    sample_size: int
    is_supported: bool
    limitation: Optional[str] = None


class HorizonEvaluationResponse(BaseModel):
    horizons: List[HorizonEvaluationItem]


class ErrorDistributionBin(BaseModel):
    bin_range: str
    count: int
    percentage: float


class ErrorAnalysisResponse(BaseModel):
    model_id: str
    metrics: MetricBreakdown
    error_distribution: List[ErrorDistributionBin]
    weekday_metrics: Optional[MetricBreakdown] = None
    weekend_metrics: Optional[MetricBreakdown] = None
    data_limitation_note: str


# =============================================================================
# 2. Congestion Intelligence Schemas
# =============================================================================
class CongestionThreshold(BaseModel):
    junction: str
    direction: str
    low_cutoff: float = Field(..., description="Upper bound for LOW (50th percentile)")
    moderate_cutoff: float = Field(..., description="Upper bound for MODERATE (75th percentile)")
    high_cutoff: float = Field(..., description="Upper bound for HIGH (90th percentile)")
    methodology: str = "Empirical historical percentiles: Low (<P50), Moderate (P50-P75), High (P75-P90), Severe (>=P90)"
    updated_at: str
    is_provisional: bool = False


class ThresholdsResponse(BaseModel):
    thresholds: List[CongestionThreshold]
    global_default: CongestionThreshold


class ClassifiedInterval(BaseModel):
    timestamp: str
    predicted_volume: float
    congestion_level: str  # LOW, MODERATE, HIGH, SEVERE
    severity_rank: int     # 0=LOW, 1=MODERATE, 2=HIGH, 3=SEVERE


class CongestionForecastResponse(BaseModel):
    junction: str
    camera_id: str
    direction: str
    horizon: str
    current_status: str
    expected_peak_interval: str
    expected_peak_volume: float
    congestion_trend: str  # INCREASING, DECREASING, STABLE
    congestion_start_time: Optional[str] = None
    congestion_duration_minutes: int = 0
    intervals: List[ClassifiedInterval]
    evidence: Dict[str, Any]
    is_provisional: bool = False


# =============================================================================
# 3. Smart Traffic Alerts Schemas
# =============================================================================
class SmartAlert(BaseModel):
    alert_id: str
    junction: str
    camera_id: str
    direction: str
    category: str        # Upcoming Congestion, Severe Congestion, Rapid Traffic Increase, Unusual Traffic Pattern, Forecast Reliability Warning, Data Quality Warning
    severity: str        # INFO, WARNING, CRITICAL
    status: str          # active, acknowledged, resolved
    detected_at: str
    expected_start: Optional[str] = None
    expected_duration_minutes: Optional[int] = None
    supporting_volume: float
    threshold_value: float
    reason: str
    model_used: str
    acknowledged_at: Optional[str] = None
    resolved_at: Optional[str] = None
    notes: Optional[str] = None


class AlertsResponse(BaseModel):
    total_alerts: int
    active_count: int
    acknowledged_count: int
    resolved_count: int
    alerts: List[SmartAlert]


# =============================================================================
# 4. Forecast Visualization Schemas
# =============================================================================
class TimelinePoint(BaseModel):
    timestamp: str
    time_label: str
    historical_volume: Optional[float] = None
    predicted_volume: Optional[float] = None
    congestion_level: Optional[str] = None
    is_synthetic: bool = False


class ForecastTimelineResponse(BaseModel):
    junction: str
    camera_id: str
    direction: str
    horizon: str
    forecast_origin_timestamp: str
    thresholds: CongestionThreshold
    timeline: List[TimelinePoint]


class JunctionComparisonItem(BaseModel):
    junction: str
    camera_id: str
    direction: str
    predicted_volume_mean: float
    predicted_volume_peak: float
    peak_timestamp: str
    congestion_level: str
    model_id: str
    model_type: str
    horizon: str
    is_supported: bool


class JunctionForecastComparisonResponse(BaseModel):
    horizon: str
    generated_at: str
    junctions: List[JunctionComparisonItem]


class ForecastHeatmapCell(BaseModel):
    junction: str
    time_interval: str
    step_index: int
    predicted_volume: float
    congestion_level: str


class ForecastHeatmapResponse(BaseModel):
    horizon: str
    intervals: List[str]
    cells: List[ForecastHeatmapCell]


# =============================================================================
# 5. Traffic Map Intelligence Schemas
# =============================================================================
class MapJunction(BaseModel):
    junction_id: str
    junction_name: str
    camera_id: str
    direction: str
    latitude: float
    longitude: float
    current_status: str       # LOW, MODERATE, HIGH, SEVERE
    latest_volume: float
    latest_timestamp: str
    predicted_volume: Optional[float] = None
    predicted_congestion: Optional[str] = None
    active_alerts_count: int = 0
    active_alerts: List[SmartAlert] = []
    has_verified_coordinates: bool = True


class MapJunctionsResponse(BaseModel):
    total_junctions: int
    junctions: List[MapJunction]
