/**
 * TrafficSense AI - Analytics & EDA API Service
 * Connects frontend dashboard to backend pattern discovery and statistical services.
 */
import { apiClient } from './client';

export interface AnalyticsFilters {
  dataset_id?: string;
  junction?: string;
  camera_id?: string;
  direction?: string;
  vehicle_category?: string;
  start_date?: string;
  end_date?: string;
}

export interface PeakObservationRecord {
  timestamp: string;
  junction: string;
  camera_id: string;
  direction: string;
  total_vehicles: number;
}

export interface AnalyticsOverview {
  dataset_id: string;
  total_records: number;
  total_vehicles: number;
  start_date: string | null;
  end_date: string | null;
  total_days: number;
  junctions_count: number;
  cameras_count: number;
  directions_count: number;
  vehicle_categories: string[];
  busiest_junction: string | null;
  busiest_hour: number | null;
  dominant_vehicle_category: string | null;
  dominant_vehicle_percentage: number | null;
  peak_observation: {
    timestamp: string;
    junction: string;
    camera_id: string;
    direction: string;
    total_vehicles: number;
  } | null;
  coverage_summary: string;
  available_junctions: string[];
  available_cameras: string[];
  available_directions: string[];
  available_dates: string[];
}

export interface HourlyDataPoint {
  hour: number;
  label: string;
  total_volume: number;
  observation_count: number;
  average_volume: number;
  median_volume: number;
  is_observed: boolean;
  category_breakdown: Record<string, number>;
  junction_breakdown: Record<string, number>;
}

export interface HourlyAnalysis {
  dataset_id: string;
  peak_hour: number | null;
  peak_hour_volume: number | null;
  lowest_hour: number | null;
  lowest_hour_volume: number | null;
  am_peak_hour: number | null;
  pm_peak_hour: number | null;
  average_hourly_volume: number;
  total_observed_hours: number;
  hourly_data: HourlyDataPoint[];
}

export interface DailyDataPoint {
  date: string;
  day_name: string;
  is_weekend: boolean;
  total_volume: number;
  intervals_count: number;
  average_interval_volume: number;
  category_breakdown: Record<string, number>;
}

export interface DailyAnalysis {
  dataset_id: string;
  total_dates: number;
  busiest_date: string | null;
  busiest_date_volume: number | null;
  quietest_date: string | null;
  quietest_date_volume: number | null;
  average_daily_volume: number;
  weekday_avg_volume: number | null;
  weekend_avg_volume: number | null;
  daily_data: DailyDataPoint[];
  coverage_note: string;
}

export interface JunctionItem {
  junction_name: string;
  is_observed: boolean;
  total_volume: number;
  percentage_of_total: number;
  camera_count: number;
  cameras: string[];
  directions: string[];
  vehicle_breakdown: Record<string, number>;
  hourly_distribution: Array<{ hour: number; volume: number }>;
  observation_count: number;
  coverage_status: string;
}

export interface JunctionAnalysis {
  dataset_id: string;
  total_junctions_observed: number;
  junctions: JunctionItem[];
}

export interface VehicleCategoryItem {
  category: string;
  display_name: string;
  total_count: number;
  percentage: number;
  hourly_trend: Array<{ hour: number; count: number }>;
  junction_split: Record<string, number>;
  direction_split: Record<string, number>;
}

export interface VehicleAnalysis {
  dataset_id: string;
  total_vehicles: number;
  categories: VehicleCategoryItem[];
}

export interface HeatmapCell {
  date: string;
  hour: number;
  label: string;
  volume: number | null;
  is_observed: boolean;
  intensity_level: 'unobserved' | 'low' | 'moderate' | 'high' | 'severe';
}

export interface HeatmapData {
  dataset_id: string;
  dates: string[];
  hours: number[];
  min_volume: number;
  max_volume: number;
  quartiles: {
    p25: number;
    p50: number;
    p75: number;
    p90: number;
  };
  cells: HeatmapCell[];
}

export interface DirectionItem {
  direction: string;
  total_volume: number;
  percentage: number;
  vehicle_breakdown: Record<string, number>;
  junction_breakdown: Record<string, number>;
}

export interface DirectionAnalysis {
  dataset_id: string;
  directions: DirectionItem[];
}

export interface DescriptiveMetric {
  mean: number;
  median: number;
  std: number;
  variance: number;
  min: number;
  max: number;
  q1: number;
  q3: number;
  iqr: number;
  skewness: number;
}

export interface StatisticalAnalysis {
  dataset_id: string;
  sample_size: number;
  metrics: Record<string, DescriptiveMetric>;
  correlation_columns: string[];
  correlation_matrix: number[][];
  disclaimer: string;
}

export interface InsightItem {
  id: string;
  category: 'peak_hours' | 'modal_split' | 'junction_flow' | 'coverage' | 'directional';
  title: string;
  description: string;
  metric_value: string;
  severity: 'info' | 'warning' | 'positive';
  timestamp?: string | null;
}

export interface InsightsResponse {
  dataset_id: string;
  generated_at: string;
  insights: InsightItem[];
}

function buildQueryString(filters: AnalyticsFilters): string {
  const params = new URLSearchParams();
  if (filters.dataset_id) params.append('dataset_id', filters.dataset_id);
  if (filters.junction) params.append('junction', filters.junction);
  if (filters.camera_id) params.append('camera_id', filters.camera_id);
  if (filters.direction) params.append('direction', filters.direction);
  if (filters.vehicle_category) params.append('vehicle_category', filters.vehicle_category);
  if (filters.start_date) params.append('start_date', filters.start_date);
  if (filters.end_date) params.append('end_date', filters.end_date);
  const q = params.toString();
  return q ? `?${q}` : '';
}

export async function fetchAnalyticsOverview(filters: AnalyticsFilters = {}): Promise<AnalyticsOverview> {
  const res = await apiClient<AnalyticsOverview>(`/api/analytics/overview${buildQueryString(filters)}`);
  return res.data;
}

export async function fetchHourlyAnalysis(filters: AnalyticsFilters = {}): Promise<HourlyAnalysis> {
  const res = await apiClient<HourlyAnalysis>(`/api/analytics/hourly${buildQueryString(filters)}`);
  return res.data;
}

export async function fetchDailyAnalysis(filters: AnalyticsFilters = {}): Promise<DailyAnalysis> {
  const res = await apiClient<DailyAnalysis>(`/api/analytics/daily${buildQueryString(filters)}`);
  return res.data;
}

export async function fetchJunctionAnalysis(filters: AnalyticsFilters = {}): Promise<JunctionAnalysis> {
  const res = await apiClient<JunctionAnalysis>(`/api/analytics/junctions${buildQueryString(filters)}`);
  return res.data;
}

export async function fetchVehicleAnalysis(filters: AnalyticsFilters = {}): Promise<VehicleAnalysis> {
  const res = await apiClient<VehicleAnalysis>(`/api/analytics/vehicles${buildQueryString(filters)}`);
  return res.data;
}

export async function fetchHeatmapData(filters: AnalyticsFilters = {}): Promise<HeatmapData> {
  const res = await apiClient<HeatmapData>(`/api/analytics/heatmap${buildQueryString(filters)}`);
  return res.data;
}

export async function fetchDirectionAnalysis(filters: AnalyticsFilters = {}): Promise<DirectionAnalysis> {
  const res = await apiClient<DirectionAnalysis>(`/api/analytics/directions${buildQueryString(filters)}`);
  return res.data;
}

export async function fetchStatisticalAnalysis(filters: AnalyticsFilters = {}): Promise<StatisticalAnalysis> {
  const res = await apiClient<StatisticalAnalysis>(`/api/analytics/statistics${buildQueryString(filters)}`);
  return res.data;
}

export async function fetchInsights(filters: AnalyticsFilters = {}): Promise<InsightsResponse> {
  const res = await apiClient<InsightsResponse>(`/api/analytics/insights${buildQueryString(filters)}`);
  return res.data;
}

export function getExportUrl(filters: AnalyticsFilters = {}, format: 'csv' | 'json' = 'csv'): string {
  const qs = buildQueryString({ ...filters });
  const connector = qs ? '&' : '?';
  const apiBase = import.meta.env.VITE_API_BASE_URL || '';
  const base = apiBase ? apiBase.replace(/\/$/, '') : '';
  return `${base}/api/analytics/export${qs}${connector}format=${format}`;
}
