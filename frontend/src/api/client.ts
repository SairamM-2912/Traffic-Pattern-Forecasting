/**
 * TrafficSense AI - Core API Client
 * Centralized fetch client with base URL resolution, timeout handling, and latency tracking.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

export interface RequestOptions extends RequestInit {
  timeoutMs?: number;
}

export class ApiError extends Error {
  public status: number;
  public statusText: string;

  constructor(message: string, status: number, statusText: string) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.statusText = statusText;
  }
}

export async function apiClient<T>(
  endpoint: string,
  options: RequestOptions = {}
): Promise<{ data: T; latencyMs: number }> {
  const { timeoutMs = 8000, ...fetchOptions } = options;
  const startTime = performance.now();

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);

  const normalizedEndpoint = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
  const fullUrl = API_BASE_URL
    ? `${API_BASE_URL.replace(/\/$/, '')}${normalizedEndpoint}`
    : normalizedEndpoint;

  const isFormData = fetchOptions.body instanceof FormData;
  const defaultHeaders: Record<string, string> = {
    Accept: 'application/json',
  };
  if (!isFormData) {
    defaultHeaders['Content-Type'] = 'application/json';
  }

  try {
    const response = await fetch(fullUrl, {
      ...fetchOptions,
      signal: controller.signal,
      headers: {
        ...defaultHeaders,
        ...fetchOptions.headers,
      },
    });

    const latencyMs = Math.round(performance.now() - startTime);

    if (!response.ok) {
      let errorMessage = `HTTP ${response.status}: ${response.statusText}`;
      try {
        const errorData = await response.json();
        if (errorData?.detail) {
          errorMessage = typeof errorData.detail === 'string' 
            ? errorData.detail 
            : JSON.stringify(errorData.detail);
        }
      } catch {
        // Non-JSON error body fallback
      }
      throw new ApiError(errorMessage, response.status, response.statusText);
    }

    const data: T = await response.json();
    return { data, latencyMs };
  } catch (err: unknown) {
    if (err instanceof ApiError) {
      throw err;
    }
    if ((err as Error)?.name === 'AbortError') {
      throw new ApiError(`Request timeout after ${timeoutMs}ms`, 408, 'Request Timeout');
    }
    const message = err instanceof Error ? err.message : 'Unknown network failure';
    throw new ApiError(message, 0, 'Network Error');
  } finally {
    clearTimeout(timeoutId);
  }
}
