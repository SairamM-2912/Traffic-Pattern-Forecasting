/**
 * TrafficSense AI - Datasets API Service
 * Connects frontend to /api/datasets endpoints for ingestion, profiling, quality, preview and processing.
 */
import { apiClient } from './client';
import {
  DatasetListResponse,
  DatasetMetadata,
  DatasetProfile,
  DataQualityReport,
  DatasetPreview,
  ProcessDatasetResponse,
} from '../types/api';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

export const datasetsApi = {
  /**
   * Fetch all registered datasets
   */
  listDatasets: async (): Promise<DatasetListResponse> => {
    const res = await apiClient<DatasetListResponse>('/api/datasets');
    return res.data;
  },

  /**
   * Upload dataset (CSV or ZIP) with native XMLHttpRequest for progress tracking
   */
  uploadDataset: (
    file: File,
    onProgress?: (percent: number) => void
  ): Promise<DatasetMetadata> => {
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      const formData = new FormData();
      formData.append('file', file);

      const normalizedEndpoint = '/api/datasets/upload';
      const fullUrl = API_BASE_URL
        ? `${API_BASE_URL.replace(/\/$/, '')}${normalizedEndpoint}`
        : normalizedEndpoint;

      xhr.open('POST', fullUrl);
      xhr.responseType = 'json';

      if (xhr.upload && onProgress) {
        xhr.upload.onprogress = (event) => {
          if (event.lengthComputable) {
            const percent = Math.round((event.loaded / event.total) * 100);
            onProgress(percent);
          }
        };
      }

      xhr.onload = () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          resolve(xhr.response as DatasetMetadata);
        } else {
          let errorMsg = `Upload failed with HTTP ${xhr.status}: ${xhr.statusText}`;
          if (xhr.response && xhr.response.detail) {
            errorMsg = typeof xhr.response.detail === 'string'
              ? xhr.response.detail
              : JSON.stringify(xhr.response.detail);
          }
          reject(new Error(errorMsg));
        }
      };

      xhr.onerror = () => {
        reject(new Error('Network error during file upload. Check backend connection.'));
      };

      xhr.send(formData);
    });
  },

  /**
   * Inspect and profile dataset schema & coverage
   */
  getProfile: async (datasetId: string): Promise<DatasetProfile> => {
    const res = await apiClient<DatasetProfile>(`/api/datasets/${datasetId}/profile`);
    return res.data;
  },

  /**
   * Evaluate dataset data quality and integrity report
   */
  getQuality: async (datasetId: string): Promise<DataQualityReport> => {
    const res = await apiClient<DataQualityReport>(`/api/datasets/${datasetId}/quality`);
    return res.data;
  },

  /**
   * Trigger data cleaning and time-series feature engineering
   */
  processDataset: async (datasetId: string): Promise<ProcessDatasetResponse> => {
    const res = await apiClient<ProcessDatasetResponse>(`/api/datasets/${datasetId}/process`, {
      method: 'POST',
      timeoutMs: 30000,
    });
    return res.data;
  },

  /**
   * Fetch paginated rows preview
   */
  getPreview: async (
    datasetId: string,
    page: number = 1,
    limit: number = 50,
    search?: string
  ): Promise<DatasetPreview> => {
    const params = new URLSearchParams({
      page: page.toString(),
      limit: limit.toString(),
    });
    if (search && search.trim()) {
      params.append('search', search.trim());
    }
    const res = await apiClient<DatasetPreview>(`/api/datasets/${datasetId}/preview?${params.toString()}`);
    return res.data;
  },

  /**
   * Get direct URL to download cleaned dataset CSV
   */
  getDownloadUrl: (datasetId: string): string => {
    const normalizedEndpoint = `/api/datasets/${datasetId}/download`;
    return API_BASE_URL
      ? `${API_BASE_URL.replace(/\/$/, '')}${normalizedEndpoint}`
      : normalizedEndpoint;
  },
};
