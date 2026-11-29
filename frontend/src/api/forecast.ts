/**
 * TrafficSense AI - Forecast & ML API Client
 * Connects frontend forecasting UI to backend inference, model registry, and training pipeline.
 */
import { apiClient } from './client';

export interface ModelSummary {
  model_id: string;
  model_type: string;
  model_subtype?: string | null;
  camera_id?: string | null;
  junction?: string | null;
  direction?: string | null;
  registered_at?: string | null;
  trained_at?: string | null;
  train_duration_s?: number | null;
  train_metrics?: Record<string, number> | null;
  val_metrics?: Record<string, number> | null;
  test_metrics?: Record<string, number> | null;
  limitation?: string | null;
  supported_horizons?: string[] | null;
}

export interface ModelListResponse {
  total_models: number;
  models: ModelSummary[];
  best_model_id?: string | null;
}

export interface ModelPerformanceResponse {
  total_models: number;
  models: ModelSummary[];
  best_model?: ModelSummary | null;
}

export interface TrainingLogEntry {
  ts: string;
  level: string;
  msg: string;
}

export interface TrainingStatusResponse {
  status: 'idle' | 'running' | 'completed' | 'failed';
  started_at?: string | null;
  completed_at?: string | null;
  progress_pct: number;
  current_step: string;
  logs: TrainingLogEntry[];
  error?: string | null;
  results?: any | null;
}

export interface PredictRequest {
  junction: string;
  camera_id: string;
  direction: string;
  horizon: string;
  model_id?: string;
  model_type?: string;
  vehicle_category?: string;
}

export interface HistoricalPoint {
  timestamp: string;
  value: number | null;
  is_synthetic: boolean;
}

export interface PredictResponse {
  supported: boolean;
  junction: string;
  camera_id: string;
  direction: string;
  horizon: string;
  steps: number;
  interval_minutes: number;
  target: string;
  model_used: string;
  model_type: string;
  model_trained_at?: string | null;
  model_val_metrics?: Record<string, number> | null;
  model_test_metrics?: Record<string, number> | null;
  last_observed_value?: number | null;
  last_observed_timestamp?: string | null;
  forecast_timestamps: string[];
  forecast_values: number[];
  forecast_values_int: number[];
  historical_context: HistoricalPoint[];
  disclaimer: string;
  generated_at: string;
  error?: string | null;
}

export interface HorizonItem {
  horizon: string;
  steps: number;
  interval_minutes: number;
  supported: boolean;
  reason?: string | null;
}

export interface AvailableHorizonsResponse {
  total_observations: number;
  horizons: HorizonItem[];
}

export interface CompareModelsResponse {
  camera_id: string;
  junction: string;
  direction: string;
  models: ModelSummary[];
  best_model_id?: string | null;
  best_model_type?: string | null;
  note?: string | null;
}

export async function fetchModels(modelType?: string): Promise<ModelListResponse> {
  const url = modelType ? `/api/ml/models?model_type=${encodeURIComponent(modelType)}` : '/api/ml/models';
  const res = await apiClient<ModelListResponse>(url);
  return res.data;
}

export async function fetchModelPerformance(junction?: string, cameraId?: string): Promise<ModelPerformanceResponse> {
  const params = new URLSearchParams();
  if (junction) params.append('junction', junction);
  if (cameraId) params.append('camera_id', cameraId);
  const q = params.toString() ? `?${params.toString()}` : '';
  const res = await apiClient<ModelPerformanceResponse>(`/api/ml/models/performance${q}`);
  return res.data;
}

export async function fetchTrainingStatus(): Promise<TrainingStatusResponse> {
  const res = await apiClient<TrainingStatusResponse>('/api/ml/training/status');
  return res.data;
}

export async function startTraining(forceRegenerate: boolean = false): Promise<TrainingStatusResponse> {
  const res = await apiClient<TrainingStatusResponse>('/api/ml/train', {
    method: 'POST',
    body: JSON.stringify({ force_regenerate: forceRegenerate }),
  });
  return res.data;
}

export async function predictTraffic(req: PredictRequest): Promise<PredictResponse> {
  const res = await apiClient<PredictResponse>('/api/forecast/predict', {
    method: 'POST',
    body: JSON.stringify(req),
  });
  return res.data;
}

export async function fetchAvailableHorizons(): Promise<AvailableHorizonsResponse> {
  const res = await apiClient<AvailableHorizonsResponse>('/api/forecast/available-horizons');
  return res.data;
}

export async function fetchModelComparison(
  junction: string,
  cameraId: string,
  direction: string
): Promise<CompareModelsResponse> {
  const params = new URLSearchParams({
    junction,
    camera_id: cameraId,
    direction,
  });
  const res = await apiClient<CompareModelsResponse>(`/api/forecast/compare?${params.toString()}`);
  return res.data;
}
