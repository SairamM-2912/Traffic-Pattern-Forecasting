/**
 * TrafficSense AI - Phase 5 API Client
 * Connects frontend dashboards to evaluation, congestion intelligence, smart alerts,
 * forecast visualization (timeline, heatmap, comparison), and geospatial map feeds.
 */
import { apiClient } from './client';

// Evaluation Types
export interface MetricBreakdown {
  mae: number;
  rmse: number;
  wape: number;
  r2: number;
  sample_size: number;
}

export interface ResidualSample {
  timestamp: string;
  actual: number;
  predicted: number;
  residual: number;
}

export interface ResidualSummary {
  mean: number;
  std: number;
  median: number;
  min: number;
  max: number;
  skewness: number;
  underprediction_pct: number;
  overprediction_pct: number;
  exact_pct: number;
  residual_samples: ResidualSample[];
}

export interface EvaluationSummary {
  overall_metrics: MetricBreakdown;
  reliability_score: number;
  reliability_label: string;
  best_model_id: string;
  best_model_type: string;
  evaluation_window: { start: string; end: string };
  underprediction_count: number;
  overprediction_count: number;
  limitation_notice: string;
}

export interface JunctionEvaluationItem {
  junction: string;
  camera_id: string;
  direction: string;
  model_id: string;
  model_type: string;
  metrics: MetricBreakdown;
  reliability_score: number;
  reliability_label: string;
}

export interface HorizonEvaluationItem {
  horizon: string;
  steps: number;
  mae: number;
  rmse: number;
  wape: number;
  r2: number;
  sample_size: number;
  is_supported: boolean;
  limitation?: string | null;
}

export interface HorizonEvaluationResponse {
  horizons: HorizonEvaluationItem[];
}

export interface ErrorDistributionBin {
  bin_range: string;
  count: number;
  percentage: number;
}

export interface ErrorAnalysisResponse {
  model_id: string;
  metrics: MetricBreakdown;
  error_distribution: ErrorDistributionBin[];
  weekday_metrics?: MetricBreakdown | null;
  weekend_metrics?: MetricBreakdown | null;
  data_limitation_note: string;
}

// Congestion Types
export interface CongestionThreshold {
  junction: string;
  direction: string;
  low_cutoff: number;
  moderate_cutoff: number;
  high_cutoff: number;
  methodology: string;
  updated_at: string;
  is_provisional: boolean;
}

export interface ThresholdsResponse {
  thresholds: CongestionThreshold[];
  global_default: CongestionThreshold;
}

export interface ClassifiedInterval {
  timestamp: string;
  predicted_volume: number;
  congestion_level: 'LOW' | 'MODERATE' | 'HIGH' | 'SEVERE';
  severity_rank: number;
}

export interface CongestionForecastResponse {
  junction: string;
  camera_id: string;
  direction: string;
  horizon: string;
  current_status: string;
  expected_peak_interval: string;
  expected_peak_volume: number;
  congestion_trend: 'INCREASING' | 'DECREASING' | 'STABLE';
  congestion_start_time?: string | null;
  congestion_duration_minutes: number;
  intervals: ClassifiedInterval[];
  evidence: Record<string, any>;
  is_provisional: boolean;
}

// Smart Alerts Types
export interface SmartAlert {
  alert_id: string;
  junction: string;
  camera_id: string;
  direction: string;
  category: string;
  severity: 'INFO' | 'WARNING' | 'CRITICAL';
  status: 'active' | 'acknowledged' | 'resolved';
  detected_at: string;
  expected_start?: string | null;
  expected_duration_minutes?: number | null;
  supporting_volume: number;
  threshold_value: number;
  reason: string;
  model_used: string;
  acknowledged_at?: string | null;
  resolved_at?: string | null;
  notes?: string | null;
}

export interface AlertsResponse {
  total_alerts: number;
  active_count: number;
  acknowledged_count: number;
  resolved_count: number;
  alerts: SmartAlert[];
}

// Forecast Visualization Types
export interface TimelinePoint {
  timestamp: string;
  time_label: string;
  historical_volume?: number | null;
  predicted_volume?: number | null;
  congestion_level?: string | null;
  is_synthetic: boolean;
}

export interface ForecastTimelineResponse {
  junction: string;
  camera_id: string;
  direction: string;
  horizon: string;
  forecast_origin_timestamp: string;
  thresholds: CongestionThreshold;
  timeline: TimelinePoint[];
}

export interface JunctionComparisonItem {
  junction: string;
  camera_id: string;
  direction: string;
  predicted_volume_mean: number;
  predicted_volume_peak: number;
  peak_timestamp: string;
  congestion_level: string;
  model_id: string;
  model_type: string;
  horizon: string;
  is_supported: boolean;
}

export interface JunctionForecastComparisonResponse {
  horizon: string;
  generated_at: string;
  junctions: JunctionComparisonItem[];
}

export interface ForecastHeatmapCell {
  junction: string;
  time_interval: string;
  step_index: number;
  predicted_volume: number;
  congestion_level: string;
}

export interface ForecastHeatmapResponse {
  horizon: string;
  intervals: string[];
  cells: ForecastHeatmapCell[];
}

// Traffic Map Types
export interface MapJunction {
  junction_id: string;
  junction_name: string;
  camera_id: string;
  direction: string;
  latitude: number;
  longitude: number;
  current_status: 'LOW' | 'MODERATE' | 'HIGH' | 'SEVERE';
  latest_volume: number;
  latest_timestamp: string;
  predicted_volume?: number | null;
  predicted_congestion?: string | null;
  active_alerts_count: number;
  active_alerts: SmartAlert[];
  has_verified_coordinates: boolean;
}

export interface MapJunctionsResponse {
  total_junctions: number;
  junctions: MapJunction[];
}

// Evaluation API
export async function fetchEvaluationSummary(junction = 'Alankar Chowk'): Promise<EvaluationSummary> {
  const res = await apiClient<EvaluationSummary>(`/api/evaluation/summary?junction=${encodeURIComponent(junction)}`);
  return res.data;
}

export async function fetchEvaluationErrors(junction = 'Alankar Chowk'): Promise<ErrorAnalysisResponse> {
  const res = await apiClient<ErrorAnalysisResponse>(`/api/evaluation/errors?junction=${encodeURIComponent(junction)}`);
  return res.data;
}

export async function fetchEvaluationByJunction(): Promise<JunctionEvaluationItem[]> {
  const res = await apiClient<JunctionEvaluationItem[]>('/api/evaluation/by-junction');
  return res.data;
}

export async function fetchEvaluationByHorizon(): Promise<HorizonEvaluationResponse> {
  const res = await apiClient<HorizonEvaluationResponse>('/api/evaluation/by-horizon');
  return res.data;
}

export async function fetchResiduals(junction = 'Alankar Chowk'): Promise<ResidualSummary> {
  const res = await apiClient<ResidualSummary>(`/api/evaluation/residuals?junction=${encodeURIComponent(junction)}`);
  return res.data;
}

// Congestion API
export async function fetchThresholds(): Promise<ThresholdsResponse> {
  const res = await apiClient<ThresholdsResponse>('/api/congestion/thresholds');
  return res.data;
}

export async function recalculateThresholds(): Promise<ThresholdsResponse> {
  const res = await apiClient<ThresholdsResponse>('/api/congestion/thresholds/recalculate', { method: 'POST' });
  return res.data;
}

export async function fetchCongestionForecast(junction = 'Alankar Chowk', horizon = '1h'): Promise<CongestionForecastResponse> {
  const res = await apiClient<CongestionForecastResponse>(
    `/api/congestion/forecast?junction=${encodeURIComponent(junction)}&horizon=${encodeURIComponent(horizon)}`
  );
  return res.data;
}

// Alerts API
export async function fetchAlerts(params: {
  junction?: string;
  severity?: string;
  category?: string;
  status?: string;
} = {}): Promise<AlertsResponse> {
  const q = new URLSearchParams();
  if (params.junction) q.append('junction', params.junction);
  if (params.severity) q.append('severity', params.severity);
  if (params.category) q.append('category', params.category);
  if (params.status) q.append('status', params.status);
  const qs = q.toString() ? `?${q.toString()}` : '';
  const res = await apiClient<AlertsResponse>(`/api/alerts${qs}`);
  return res.data;
}

export async function generateAlerts(): Promise<SmartAlert[]> {
  const res = await apiClient<SmartAlert[]>('/api/alerts/generate', { method: 'POST' });
  return res.data;
}

export async function acknowledgeAlert(alertId: string, notes?: string): Promise<SmartAlert> {
  const res = await apiClient<SmartAlert>(`/api/alerts/${encodeURIComponent(alertId)}/acknowledge`, {
    method: 'PATCH',
    body: JSON.stringify({ notes }),
  });
  return res.data;
}

export async function resolveAlert(alertId: string, notes?: string): Promise<SmartAlert> {
  const res = await apiClient<SmartAlert>(`/api/alerts/${encodeURIComponent(alertId)}/resolve`, {
    method: 'PATCH',
    body: JSON.stringify({ notes }),
  });
  return res.data;
}

// Forecast Visualization API
export async function fetchForecastTimeline(junction = 'Alankar Chowk', horizon = '1h'): Promise<ForecastTimelineResponse> {
  const res = await apiClient<ForecastTimelineResponse>(
    `/api/forecast/timeline?junction=${encodeURIComponent(junction)}&horizon=${encodeURIComponent(horizon)}`
  );
  return res.data;
}

export async function fetchJunctionComparison(horizon = '1h'): Promise<JunctionForecastComparisonResponse> {
  const res = await apiClient<JunctionForecastComparisonResponse>(
    `/api/forecast/junction-comparison?horizon=${encodeURIComponent(horizon)}`
  );
  return res.data;
}

export async function fetchForecastHeatmap(horizon = '1h'): Promise<ForecastHeatmapResponse> {
  const res = await apiClient<ForecastHeatmapResponse>(
    `/api/forecast/heatmap?horizon=${encodeURIComponent(horizon)}`
  );
  return res.data;
}

// Map API
export async function fetchMapJunctions(): Promise<MapJunctionsResponse> {
  const res = await apiClient<MapJunctionsResponse>('/api/map/junctions');
  return res.data;
}
