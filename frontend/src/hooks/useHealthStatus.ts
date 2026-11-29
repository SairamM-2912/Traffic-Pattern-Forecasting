import { useState, useEffect, useCallback } from 'react';
import { healthService } from '../services/healthService';
import { HealthResponse } from '../types/api';

export interface HealthState {
  data: HealthResponse | null;
  isLoading: boolean;
  error: string | null;
  latencyMs: number | null;
  lastChecked: Date | null;
}

export function useHealthStatus(pollIntervalMs = 15000) {
  const [state, setState] = useState<HealthState>({
    data: null,
    isLoading: true,
    error: null,
    latencyMs: null,
    lastChecked: null,
  });

  const checkHealth = useCallback(async () => {
    const start = performance.now();
    try {
      const response = await healthService.getSystemHealth();
      const elapsed = Math.round(performance.now() - start);

      setState({
        data: response,
        isLoading: false,
        error: null,
        latencyMs: elapsed,
        lastChecked: new Date(),
      });
    } catch (err) {
      setState((prev) => ({
        ...prev,
        isLoading: false,
        error: err instanceof Error ? err.message : 'Backend unreachable',
        latencyMs: null,
        lastChecked: new Date(),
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
