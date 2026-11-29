import { apiClient } from './api';
import { HealthResponse, SubsystemStatusResponse } from '../types/api';

/**
 * Health & Diagnostics Service
 */
export const healthService = {
  /**
   * Fetches high-level system health from GET /api/health
   */
  getSystemHealth: async (): Promise<HealthResponse> => {
    return apiClient.get<HealthResponse>('/api/health');
  },

  /**
   * Fetches status of the traffic telemetry pipeline
   */
  getTrafficStatus: async (): Promise<SubsystemStatusResponse> => {
    return apiClient.get<SubsystemStatusResponse>('/api/v1/traffic/status');
  },

  /**
   * Fetches status of the forecasting pipeline
   */
  getForecastStatus: async (): Promise<SubsystemStatusResponse> => {
    return apiClient.get<SubsystemStatusResponse>('/api/v1/forecast/status');
  },

  /**
   * Fetches status of the dataset management pipeline
   */
  getDatasetsStatus: async (): Promise<SubsystemStatusResponse> => {
    return apiClient.get<SubsystemStatusResponse>('/api/v1/datasets/status');
  },
};
