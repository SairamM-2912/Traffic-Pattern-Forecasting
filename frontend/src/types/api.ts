export interface ServiceComponent {
  status: 'operational' | 'ready' | 'initialized' | 'deferred' | 'degraded' | string;
  details?: string;
}

export interface HealthResponse {
  status: 'healthy' | 'degraded' | 'unhealthy' | string;
  service: string;
  version: string;
  environment: string;
  timestamp: string;
  uptime_seconds: number;
  components: Record<string, ServiceComponent>;
}

export interface ApiState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
  lastUpdated: Date | null;
  latencyMs: number | null;
}

export interface SubsystemStatusResponse {
  status: string;
  description: string;
  [key: string]: unknown;
}

export interface DatasetMetadata {
  id: string;
  name: string;
  source: string;
  filename: string;
  file_type: string;
  file_size_bytes: number;
  upload_timestamp: string;
  status: 'pending_upload' | 'uploaded' | 'inspected' | 'processing' | 'processed' | 'failed' | string;
  file_count: number;
  raw_files: string[];
  total_records?: number | null;
  processed_records?: number | null;
  error_message?: string | null;
  processed_file_path?: string | null;
}

export interface DatasetListResponse {
  datasets: DatasetMetadata[];
  total: number;
}

export interface ColumnSummary {
  name: string;
  dtype: string;
  non_null_count: number;
  null_count: number;
  null_percentage: number;
  unique_count: number;
  sample_values: (string | number | boolean)[];
}

export interface TimestampDiagnostics {
  detected_column?: string | null;
  inferred_format?: string | null;
  min_timestamp?: string | null;
  max_timestamp?: string | null;
  total_span_days?: number | null;
  dominant_sampling_interval?: string | null;
  sampling_gaps_count: number;
  irregular_intervals: Record<string, unknown>[];
}

export interface CameraCoverage {
  camera_id: string;
  junction?: string | null;
  record_count: number;
  date_count: number;
  min_date?: string | null;
  max_date?: string | null;
  directions: string[];
}

export interface DatasetProfile {
  dataset_id: string;
  dataset_name: string;
  generated_at: string;
  file_count: number;
  files: string[];
  total_records: number;
  columns: ColumnSummary[];
  detected_cameras: string[];
  detected_junctions: string[];
  detected_directions: string[];
  detected_vehicle_categories: string[];
  timestamp_info: TimestampDiagnostics;
  camera_coverage: CameraCoverage[];
}

export interface MissingValueDetail {
  count: number;
  percentage: number;
  status: 'clean' | 'warning' | 'critical';
}

export interface DataQualityReport {
  dataset_id: string;
  evaluated_at: string;
  total_records: number;
  total_columns: number;
  missing_value_summary: Record<string, MissingValueDetail>;
  duplicate_record_count: number;
  duplicate_record_percentage: number;
  invalid_value_summary: {
    negative_traffic_counts: Record<string, number>;
    corrupted_timestamps: number;
    total_invalid_anomalies: number;
  };
  timestamp_consistency: {
    has_timestamp_column: boolean;
    column_name?: string | null;
    sampling_interval?: string | null;
    gap_occurrences: number;
    temporal_span_days?: number | null;
  };
  camera_coverage_summary: {
    total_cameras: number;
    cameras_detected: string[];
    average_records_per_camera: number;
  };
  overall_health_score: number;
  recommendations: string[];
}

export interface DatasetPreview {
  dataset_id: string;
  total_rows: number;
  page: number;
  page_size: number;
  total_pages: number;
  columns: string[];
  data_types: Record<string, string>;
  rows: Record<string, unknown>[];
}

export interface ProcessDatasetResponse {
  dataset_id: string;
  status: string;
  message: string;
  cleaned_records: number;
  removed_duplicates: number;
  imputed_values: number;
  derived_features: string[];
  output_files: Record<string, string>;
}
