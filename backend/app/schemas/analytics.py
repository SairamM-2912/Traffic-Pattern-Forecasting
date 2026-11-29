"""
TrafficSense AI - Exploratory Data Analysis (EDA) Schemas
Defines request and response models for historical traffic pattern analysis.
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class AnalyticsFilterParams(BaseModel):
    """Filter parameters applicable across analytics endpoints."""
    dataset_id: Optional[str] = Field("pune-traffic", description="Dataset identifier")
    junction: Optional[str] = Field(None, description="Filter by junction name")
    camera_id: Optional[str] = Field(None, description="Filter by camera ID")
    direction: Optional[str] = Field(None, description="Filter by directional flow")
    vehicle_category: Optional[str] = Field(None, description="Filter by vehicle type")
    start_date: Optional[str] = Field(None, description="Filter start date YYYY-MM-DD")
    end_date: Optional[str] = Field(None, description="Filter end date YYYY-MM-DD")


class PeakObservationRecord(BaseModel):
    timestamp: str
    junction: str
    camera_id: str
    direction: str
    total_vehicles: int


class AnalyticsOverviewResponse(BaseModel):
    dataset_id: str
    total_records: int
    total_vehicles: int
    start_date: Optional[str]
    end_date: Optional[str]
    total_days: int
    junctions_count: int
    cameras_count: int
    directions_count: int
    vehicle_categories: List[str]
    busiest_junction: Optional[str]
    busiest_hour: Optional[int]
    dominant_vehicle_category: Optional[str]
    dominant_vehicle_percentage: Optional[float]
    peak_observation: Optional[PeakObservationRecord]
    coverage_summary: str
    available_junctions: List[str]
    available_cameras: List[str]
    available_directions: List[str]
    available_dates: List[str]


class HourlyDataPoint(BaseModel):
    hour: int
    label: str
    total_volume: int
    observation_count: int
    average_volume: float
    median_volume: float
    is_observed: bool
    category_breakdown: Dict[str, float]
    junction_breakdown: Dict[str, float]


class HourlyAnalysisResponse(BaseModel):
    dataset_id: str
    peak_hour: Optional[int]
    peak_hour_volume: Optional[float]
    lowest_hour: Optional[int]
    lowest_hour_volume: Optional[float]
    am_peak_hour: Optional[int]
    pm_peak_hour: Optional[int]
    average_hourly_volume: float
    total_observed_hours: int
    hourly_data: List[HourlyDataPoint]


class DailyDataPoint(BaseModel):
    date: str
    day_name: str
    is_weekend: bool
    total_volume: int
    intervals_count: int
    average_interval_volume: float
    category_breakdown: Dict[str, int]


class DailyAnalysisResponse(BaseModel):
    dataset_id: str
    total_dates: int
    busiest_date: Optional[str]
    busiest_date_volume: Optional[int]
    quietest_date: Optional[str]
    quietest_date_volume: Optional[int]
    average_daily_volume: float
    weekday_avg_volume: Optional[float]
    weekend_avg_volume: Optional[float]
    daily_data: List[DailyDataPoint]
    coverage_note: str


class JunctionItem(BaseModel):
    junction_name: str
    is_observed: bool
    total_volume: int
    percentage_of_total: float
    camera_count: int
    cameras: List[str]
    directions: List[str]
    vehicle_breakdown: Dict[str, int]
    hourly_distribution: List[Dict[str, Any]]
    observation_count: int
    coverage_status: str


class JunctionAnalysisResponse(BaseModel):
    dataset_id: str
    total_junctions_observed: int
    junctions: List[JunctionItem]


class VehicleCategoryItem(BaseModel):
    category: str
    display_name: str
    total_count: int
    percentage: float
    hourly_trend: List[Dict[str, Any]]
    junction_split: Dict[str, int]
    direction_split: Dict[str, int]


class VehicleAnalysisResponse(BaseModel):
    dataset_id: str
    total_vehicles: int
    categories: List[VehicleCategoryItem]


class HeatmapCell(BaseModel):
    date: str
    hour: int
    label: str
    volume: Optional[float]
    is_observed: bool
    intensity_level: str  # 'unobserved', 'low', 'moderate', 'high', 'severe'


class HeatmapResponse(BaseModel):
    dataset_id: str
    dates: List[str]
    hours: List[int]
    min_volume: float
    max_volume: float
    quartiles: Dict[str, float]
    cells: List[HeatmapCell]


class DirectionItem(BaseModel):
    direction: str
    total_volume: int
    percentage: float
    vehicle_breakdown: Dict[str, int]
    junction_breakdown: Dict[str, int]


class DirectionAnalysisResponse(BaseModel):
    dataset_id: str
    directions: List[DirectionItem]


class DescriptiveMetric(BaseModel):
    mean: float
    median: float
    std: float
    variance: float
    min: float
    max: float
    q1: float
    q3: float
    iqr: float
    skewness: float


class StatisticalAnalysisResponse(BaseModel):
    dataset_id: str
    sample_size: int
    metrics: Dict[str, DescriptiveMetric]
    correlation_columns: List[str]
    correlation_matrix: List[List[float]]
    disclaimer: str


class InsightItem(BaseModel):
    id: str
    category: str  # 'peak_hours', 'modal_split', 'junction_flow', 'coverage', 'directional'
    title: str
    description: str
    metric_value: str
    severity: str  # 'info', 'warning', 'positive'
    timestamp: Optional[str] = None


class InsightsResponse(BaseModel):
    dataset_id: str
    generated_at: str
    insights: List[InsightItem]
