import { useState, useEffect, useCallback } from 'react';
import { apiClient } from './client';
import { HealthResponse, ApiState } from '../types/api';

/**
 * Direct call to GET /api/health
 */
export async function getSystemHealth(): Promise<{ data: HealthResponse; latencyMs: number }> {
  return apiClient<HealthResponse>('/api/health');
}

/**
 * Custom React hook for live health telemetry polling and state management
 */
export function useSystemHealth(pollIntervalMs: number = 15000) {
  const [state, setState] = useState<ApiState<HealthResponse>>({
    data: null,
    loading: true,
    error: null,
    lastUpdated: null,
    latencyMs: null,
  });

  const checkHealth = useCallback(async () => {
    setState((prev: ApiState<HealthResponse>) => ({ ...prev, loading: !prev.data }));
    try {
      const { data, latencyMs } = await getSystemHealth();
      setState({
        data,
        loading: false,
        error: null,
        lastUpdated: new Date(),
        latencyMs,
      });
    } catch (err: unknown) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to reach API gateway';
      setState((prev: ApiState<HealthResponse>) => ({
        ...prev,
        loading: false,
        error: errorMessage,
        lastUpdated: new Date(),
        latencyMs: null,
      }));
    }
  }, []);

  useEffect(() => {
    checkHealth();
    if (pollIntervalMs > 0) {
      const interval = setInterval(checkHealth, pollIntervalMs);
      return () => clearInterval(interval);
    }
  }, [checkHealth, pollIntervalMs]);

  return {
    ...state,
    refetch: checkHealth,
  };
}
