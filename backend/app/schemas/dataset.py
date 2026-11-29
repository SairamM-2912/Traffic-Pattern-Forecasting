"""
Pydantic schemas for Dataset Ingestion, Inspection, Profiling, and Quality Reporting.
"""
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field


class DatasetMetadata(BaseModel):
    id: str
    name: str
    source: str
    filename: str
    file_type: str  # 'csv' or 'zip'
    file_size_bytes: int
    upload_timestamp: str
    status: str  # 'pending_upload', 'uploaded', 'inspected', 'processing', 'processed', 'failed'
    file_count: int = 1
    raw_files: List[str] = Field(default_factory=list)
    total_records: Optional[int] = None
    processed_records: Optional[int] = None
    error_message: Optional[str] = None
    processed_file_path: Optional[str] = None


class DatasetListResponse(BaseModel):
    datasets: List[DatasetMetadata]
    total: int


class ColumnSummary(BaseModel):
    name: str
    dtype: str
    non_null_count: int
    null_count: int
    null_percentage: float
    unique_count: int
    sample_values: List[Any] = Field(default_factory=list)


class TimestampDiagnostics(BaseModel):
    detected_column: Optional[str] = None
    inferred_format: Optional[str] = None
    min_timestamp: Optional[str] = None
    max_timestamp: Optional[str] = None
    total_span_days: Optional[float] = None
    dominant_sampling_interval: Optional[str] = None
    sampling_gaps_count: int = 0
    irregular_intervals: List[Dict[str, Any]] = Field(default_factory=list)


class CameraCoverage(BaseModel):
    camera_id: str
    junction: Optional[str] = None
    record_count: int
    date_count: int
    min_date: Optional[str] = None
    max_date: Optional[str] = None
    directions: List[str] = Field(default_factory=list)


class DatasetProfile(BaseModel):
    dataset_id: str
    dataset_name: str
    generated_at: str
    file_count: int
    files: List[str]
    total_records: int
    columns: List[ColumnSummary]
    detected_cameras: List[str] = Field(default_factory=list)
    detected_junctions: List[str] = Field(default_factory=list)
    detected_directions: List[str] = Field(default_factory=list)
    detected_vehicle_categories: List[str] = Field(default_factory=list)
    timestamp_info: TimestampDiagnostics
    camera_coverage: List[CameraCoverage] = Field(default_factory=list)


class DataQualityReport(BaseModel):
    dataset_id: str
    evaluated_at: str
    total_records: int
    total_columns: int
    missing_value_summary: Dict[str, Dict[str, Any]]
    duplicate_record_count: int
    duplicate_record_percentage: float
    invalid_value_summary: Dict[str, Any]
    timestamp_consistency: Dict[str, Any]
    camera_coverage_summary: Dict[str, Any]
    overall_health_score: float  # 0 to 100
    recommendations: List[str] = Field(default_factory=list)


class DatasetPreview(BaseModel):
    dataset_id: str
    total_rows: int
    page: int
    page_size: int
    total_pages: int
    columns: List[str]
    data_types: Dict[str, str]
    rows: List[Dict[str, Any]]


class ProcessDatasetResponse(BaseModel):
    dataset_id: str
    status: str
    message: str
    cleaned_records: int
    removed_duplicates: int
    imputed_values: int
    derived_features: List[str]
    output_files: Dict[str, str]
