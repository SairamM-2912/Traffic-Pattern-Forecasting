import React, { useState, useEffect, useCallback, useRef } from 'react';
import {
  Upload,
  AlertTriangle,
  CheckCircle2,
  Download,
  RefreshCw,
  Search,
  ChevronLeft,
  ChevronRight,
  ShieldCheck,
  PlayCircle,
  Info,
} from 'lucide-react';
import { PageHeader } from '../components/common/PageHeader';
import { Card } from '../components/common/Card';
import { StatusBadge } from '../components/common/StatusBadge';
import { SEO } from '../components/common/SEO';
import { datasetsApi } from '../api/datasets';
import {
  DatasetMetadata,
  DatasetProfile,
  DataQualityReport,
  DatasetPreview,
} from '../types/api';

export const DatasetManagementPage: React.FC = () => {
  // Datasets state
  const [datasets, setDatasets] = useState<DatasetMetadata[]>([]);
  const [selectedDatasetId, setSelectedDatasetId] = useState<string>('pune-traffic');
  const [loadingDatasets, setLoadingDatasets] = useState<boolean>(true);
  const [datasetError, setDatasetError] = useState<string | null>(null);

  // Active dataset details
  const [profile, setProfile] = useState<DatasetProfile | null>(null);
  const [quality, setQuality] = useState<DataQualityReport | null>(null);
  const [preview, setPreview] = useState<DatasetPreview | null>(null);
  const [loadingDetails, setLoadingDetails] = useState<boolean>(false);

  // Preview controls
  const [previewPage, setPreviewPage] = useState<number>(1);
  const [previewSearch, setPreviewSearch] = useState<string>('');
  const [searchQuery, setSearchQuery] = useState<string>('');

  // Upload state
  const [isDragging, setIsDragging] = useState<boolean>(false);
  const [uploading, setUploading] = useState<boolean>(false);
  const [uploadProgress, setUploadProgress] = useState<number>(0);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [uploadSuccess, setUploadSuccess] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Processing state
  const [processing, setProcessing] = useState<boolean>(false);
  const [processResult, setProcessResult] = useState<{
    cleaned_records: number;
    removed_duplicates: number;
    imputed_values: number;
    derived_features: string[];
    message: string;
  } | null>(null);

  // 1. Load registered datasets
  const loadDatasets = useCallback(async () => {
    setLoadingDatasets(true);
    setDatasetError(null);
    try {
      const data = await datasetsApi.listDatasets();
      setDatasets(data.datasets);
      if (data.datasets.length > 0) {
        // Default to pune-traffic if present, otherwise first
        const hasPune = data.datasets.some((d) => d.id === 'pune-traffic');
        if (!hasPune) {
          setSelectedDatasetId(data.datasets[0].id);
        }
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Failed to connect to dataset registry';
      setDatasetError(msg);
    } finally {
      setLoadingDatasets(false);
    }
  }, []);

  useEffect(() => {
    loadDatasets();
  }, [loadDatasets]);

  // Current selected dataset metadata
  const selectedDataset = datasets.find((d) => d.id === selectedDatasetId) || datasets[0];

  // 2. Load profile, quality, and preview for selected dataset
  const loadDatasetDetails = useCallback(async (id: string, page: number = 1, search: string = '') => {
    if (!id) return;
    setLoadingDetails(true);
    setProcessResult(null);

    // Profile & Quality can be fetched if files exist
    try {
      const [profData, qualData] = await Promise.allSettled([
        datasetsApi.getProfile(id),
        datasetsApi.getQuality(id),
      ]);

      if (profData.status === 'fulfilled') {
        setProfile(profData.value);
      } else {
        setProfile(null);
      }

      if (qualData.status === 'fulfilled') {
        setQuality(qualData.value);
      } else {
        setQuality(null);
      }

      // Preview
      try {
        const prevData = await datasetsApi.getPreview(id, page, 25, search);
        setPreview(prevData);
      } catch {
        setPreview(null);
      }
    } catch (err: unknown) {
      console.error('Error fetching dataset details:', err);
    } finally {
      setLoadingDetails(false);
    }
  }, []);

  useEffect(() => {
    if (selectedDataset && selectedDataset.status !== 'pending_upload') {
      loadDatasetDetails(selectedDataset.id, previewPage, searchQuery);
    } else {
      setProfile(null);
      setQuality(null);
      setPreview(null);
    }
  }, [selectedDataset, previewPage, searchQuery, loadDatasetDetails]);

  // 3. Handle File Upload
  const handleUploadFile = async (file: File) => {
    const ext = file.name.slice(file.name.lastIndexOf('.')).toLowerCase();
    if (!['.csv', '.zip'].includes(ext)) {
      setUploadError(`Unsupported file format '${ext}'. Please upload a CSV (.csv) or ZIP archive (.zip).`);
      return;
    }

    setUploading(true);
    setUploadProgress(0);
    setUploadError(null);
    setUploadSuccess(null);

    try {
      const meta = await datasetsApi.uploadDataset(file, (pct) => setUploadProgress(pct));
      setUploadSuccess(`Successfully ingested '${file.name}'. Indexing records...`);
      await loadDatasets();
      setSelectedDatasetId(meta.id);
      loadDatasetDetails(meta.id, 1, '');
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'File upload failed';
      setUploadError(msg);
    } finally {
      setUploading(false);
      setUploadProgress(0);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleUploadFile(e.dataTransfer.files[0]);
    }
  };

  // 4. Handle Process Dataset
  const handleProcess = async () => {
    if (!selectedDataset) return;
    setProcessing(true);
    setUploadError(null);
    try {
      const res = await datasetsApi.processDataset(selectedDataset.id);
      setProcessResult({
        cleaned_records: res.cleaned_records,
        removed_duplicates: res.removed_duplicates,
        imputed_values: res.imputed_values,
        derived_features: res.derived_features,
        message: res.message,
      });
      await loadDatasets();
      loadDatasetDetails(selectedDataset.id, 1, searchQuery);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Processing failed';
      setUploadError(msg);
    } finally {
      setProcessing(false);
    }
  };

  // 5. Trigger Search
  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPreviewPage(1);
    setSearchQuery(previewSearch);
  };

  const formatBytes = (bytes: number) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`;
  };

  return (
    <div className="space-y-6">
      <SEO
        title="Dataset Management & Ingestion"
        description="Pune Heterogeneous Traffic Count dataset ingestion, schema validation, data quality diagnostics, and preprocessing pipelines."
      />
      <PageHeader
        title="Dataset Management & Data Preparation"
        subtitle="Ingestion, automated schema profiling, quality integrity reporting, and time-series feature engineering."
        badge={
          <StatusBadge
            status={
              selectedDataset?.status === 'processed'
                ? 'operational'
                : selectedDataset?.status === 'uploaded' || selectedDataset?.status === 'ready'
                ? 'ready'
                : 'initialized'
            }
            label={
              selectedDataset?.status === 'processed'
                ? 'Processed & Ready'
                : selectedDataset?.status === 'uploaded' || selectedDataset?.status === 'ready'
                ? 'Ingested'
                : 'Awaiting Upload'
            }
          />
        }
        actions={
          <button
            onClick={() => {
              loadDatasets();
              if (selectedDataset) loadDatasetDetails(selectedDataset.id, previewPage, searchQuery);
            }}
            disabled={loadingDatasets || loadingDetails}
            className="px-3 py-1.5 rounded-lg text-xs font-medium bg-white text-slate-700 border border-slate-200 hover:bg-slate-50 transition-colors flex items-center gap-1.5 shadow-xs disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 text-slate-500 ${loadingDatasets || loadingDetails ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
        }
      />

      {/* Dataset Selection Tabs if multiple datasets exist */}
      {datasets.length > 1 && (
        <div className="flex items-center gap-2 overflow-x-auto pb-2 border-b border-slate-200">
          <span className="text-xs uppercase text-slate-500 mr-2 font-medium">Dataset:</span>
          {datasets.map((d) => (
            <button
              key={d.id}
              onClick={() => {
                setSelectedDatasetId(d.id);
                setPreviewPage(1);
                setSearchQuery('');
                setPreviewSearch('');
              }}
              className={`px-3 py-1.5 rounded-lg text-xs whitespace-nowrap transition-all border ${
                selectedDatasetId === d.id
                  ? 'bg-[#167D83] text-white border-transparent shadow-xs font-semibold'
                  : 'bg-white text-slate-600 border-slate-200 hover:text-slate-900 hover:bg-slate-50'
              }`}
            >
              {d.name}
            </button>
          ))}
        </div>
      )}

      {/* Section A & B: Upload Zone & Dataset Information */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Upload Zone */}
        <Card
          className="lg:col-span-1 flex flex-col justify-between"
          title="Ingest Traffic Dataset"
          subtitle="Supports CSV observations or ZIP archives (Pune Heterogeneous Traffic Count)"
        >
          <div
            onDragOver={(e) => {
              e.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-all flex flex-col items-center justify-center min-h-[200px] ${
              isDragging
                ? 'border-[#167D83] bg-[#E6F4F5]/50'
                : 'border-slate-300 hover:border-[#167D83] bg-slate-50/60 hover:bg-slate-50'
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".csv,.zip"
              className="hidden"
              onChange={(e) => {
                if (e.target.files && e.target.files.length > 0) {
                  handleUploadFile(e.target.files[0]);
                }
              }}
            />

            <div className="w-12 h-12 rounded-xl bg-white border border-slate-200 flex items-center justify-center text-[#167D83] mb-3 shadow-xs">
              {uploading ? (
                <RefreshCw className="w-6 h-6 animate-spin text-[#167D83]" />
              ) : (
                <Upload className="w-6 h-6 text-[#167D83]" />
              )}
            </div>

            <div className="text-xs font-mono font-semibold text-slate-800">
              {uploading ? 'Ingesting & Validating Archive...' : 'Click to Upload or Drag & Drop'}
            </div>
            <div className="text-[11px] text-slate-500 mt-1">
              Supports .csv and .zip (e.g. traffic.zip)
            </div>
            <div className="text-[10px] font-mono text-[#167D83] font-medium mt-2">
              Max file size: 250 MB • Path Traversal Protected
            </div>
          </div>

          {/* Upload Progress Bar */}
          {uploading && (
            <div className="mt-4 space-y-1">
              <div className="flex justify-between text-[11px] font-mono text-slate-600">
                <span>Uploading...</span>
                <span>{uploadProgress}%</span>
              </div>
              <div className="w-full bg-slate-200 rounded-full h-1.5 overflow-hidden">
                <div
                  className="bg-[#167D83] h-1.5 transition-all duration-150"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
            </div>
          )}

          {/* Feedback Alerts */}
          {uploadError && (
            <div className="mt-3 p-3 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-800 flex items-start gap-2 shadow-xs">
              <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
              <div className="break-words">{uploadError}</div>
            </div>
          )}

          {uploadSuccess && (
            <div className="mt-3 p-3 rounded-lg bg-teal-50 border border-teal-200 text-xs text-teal-800 flex items-start gap-2 shadow-xs">
              <CheckCircle2 className="w-4 h-4 text-teal-600 shrink-0 mt-0.5" />
              <div>{uploadSuccess}</div>
            </div>
          )}
        </Card>

        {/* Dataset Metadata Information Card */}
        <Card
          className="lg:col-span-2"
          title={selectedDataset?.name || 'Dataset Information'}
          subtitle={`Source: ${selectedDataset?.source || 'Pune Metropolitan'} • Dataset ID: ${selectedDataset?.id || 'pune-traffic'}`}
          action={
            selectedDataset?.status === 'processed' ? (
              <a
                href={datasetsApi.getDownloadUrl(selectedDataset.id)}
                download
                className="px-3 py-1.5 rounded-lg text-xs font-medium bg-[#167D83] text-white hover:bg-[#126469] transition-colors flex items-center gap-1.5 shadow-xs"
              >
                <Download className="w-3.5 h-3.5" />
                <span>Download Cleaned CSV</span>
              </a>
            ) : null
          }
        >
          {datasetError ? (
            <div className="p-4 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-xs font-mono">
              {datasetError}
            </div>
          ) : selectedDataset ? (
            <div className="space-y-4">
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="p-3 rounded-lg bg-slate-50/80 border border-slate-200/80">
                  <div className="text-xs text-slate-500">File Type</div>
                  <div className="text-sm font-semibold text-slate-900 uppercase mt-0.5">
                    {selectedDataset.file_type}
                  </div>
                </div>

                <div className="p-3 rounded-lg bg-slate-50/80 border border-slate-200/80">
                  <div className="text-xs text-slate-500">Archive Size</div>
                  <div className="text-sm font-semibold text-slate-900 tabular-nums mt-0.5">
                    {formatBytes(selectedDataset.file_size_bytes)}
                  </div>
                </div>

                <div className="p-3 rounded-lg bg-slate-50/80 border border-slate-200/80">
                  <div className="text-xs text-slate-500">Raw Files</div>
                  <div className="text-sm font-semibold text-slate-900 tabular-nums mt-0.5">
                    {selectedDataset.file_count} CSV{selectedDataset.file_count > 1 ? 's' : ''}
                  </div>
                </div>

                <div className="p-3 rounded-lg bg-slate-50/80 border border-slate-200/80">
                  <div className="text-xs text-slate-500">Observations</div>
                  <div className="text-sm font-semibold text-slate-900 tabular-nums mt-0.5">
                    {profile ? profile.total_records.toLocaleString() : selectedDataset.total_records?.toLocaleString() || 'Pending Ingest'}
                  </div>
                </div>
              </div>

              {/* Status Message / Pending Banner */}
              {selectedDataset.status === 'pending_upload' && (
                <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 flex items-start gap-3 shadow-xs">
                  <Info className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
                  <div className="space-y-1 text-xs">
                    <div className="font-mono font-bold text-amber-900 uppercase">
                      Dataset Ingestion Pending
                    </div>
                    <p className="text-slate-700 leading-relaxed">
                      The Pune Heterogeneous Traffic Count dataset (traffic.zip or CSV observations from Alankar, Jehangir, and RTO Chowk) has not been ingested yet.
                      Upload the dataset via the upload box above or place it into <code className="text-[#167D83] font-mono font-semibold">data/raw/pune/</code>.
                    </p>
                  </div>
                </div>
              )}

              {/* Processing Controls & Status Bar */}
              {selectedDataset.status !== 'pending_upload' && (
                <div className="p-4 rounded-xl bg-slate-50/80 border border-slate-200 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-xs">
                  <div className="space-y-0.5">
                    <div className="text-xs font-mono font-bold text-slate-900 flex items-center gap-2">
                      <span>Pipeline Status:</span>
                      <StatusBadge status={selectedDataset.status} size="sm" />
                    </div>
                    <div className="text-[11px] text-slate-600">
                      {selectedDataset.status === 'processed'
                        ? 'Cleaned CSV and time-series derived features are saved and ready for ML forecasting.'
                        : 'Raw files ingested. Ready for deduplication, imputation, and time-series feature engineering.'}
                    </div>
                  </div>

                  <button
                    onClick={handleProcess}
                    disabled={processing}
                    className="px-3.5 py-2 rounded-lg text-xs font-medium bg-[#172B3A] hover:bg-[#20374A] text-white transition-colors flex items-center gap-2 shadow-xs disabled:opacity-50 shrink-0"
                  >
                    <PlayCircle className={`w-3.5 h-3.5 ${processing ? 'animate-spin' : ''}`} />
                    <span>{processing ? 'Processing Pipeline...' : 'Process Dataset'}</span>
                  </button>
                </div>
              )}

              {/* Processing Results Summary Alert */}
              {processResult && (
                <div className="p-4 rounded-xl bg-[#E6F4F5] border border-[#B8E0E3] space-y-2 shadow-xs">
                  <div className="flex items-center gap-2 text-xs font-mono font-bold text-[#126469]">
                    <CheckCircle2 className="w-4 h-4 text-[#167D83]" />
                    <span>{processResult.message}</span>
                  </div>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs font-mono pt-1">
                    <div className="text-slate-700">
                      Cleaned: <span className="text-[#167D83] font-bold">{processResult.cleaned_records}</span>
                    </div>
                    <div className="text-slate-700">
                      Deduplicated: <span className="text-slate-900 font-bold">{processResult.removed_duplicates}</span>
                    </div>
                    <div className="text-slate-700">
                      Zero-Imputed: <span className="text-amber-700 font-bold">{processResult.imputed_values}</span>
                    </div>
                    <div className="text-slate-700">
                      Derived Features: <span className="text-slate-900 font-bold">{processResult.derived_features.length}</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ) : null}
        </Card>
      </div>

      {/* Section C: Data Quality & Integrity Diagnostics */}
      {quality && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-emerald-600" />
              <span>Data Quality & Integrity Diagnostics</span>
            </h2>
            <div className="flex items-center gap-2 text-xs">
              <span className="text-slate-500 font-medium">Health Score:</span>
              <span
                className={`font-semibold px-2.5 py-0.5 rounded-full text-xs tabular-nums ${
                  quality.overall_health_score >= 85
                    ? 'bg-emerald-50 text-emerald-800 border border-emerald-200'
                    : quality.overall_health_score >= 70
                    ? 'bg-amber-50 text-amber-800 border border-amber-200'
                    : 'bg-rose-50 text-rose-800 border border-rose-200'
                }`}
              >
                {quality.overall_health_score} / 100
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* Missing Values Card */}
            <Card title="Missing Values Analysis">
              <div className="space-y-2 max-h-48 overflow-y-auto pr-1">
                {Object.entries(quality.missing_value_summary).map(([col, detail]) => (
                  <div
                    key={col}
                    className="p-2 rounded-lg bg-slate-50 border border-slate-200/80 flex items-center justify-between text-xs font-mono"
                  >
                    <span className="text-slate-800 truncate max-w-[140px] font-medium">{col}</span>
                    <div className="flex items-center gap-2">
                      <span className="text-slate-500 text-[11px]">{detail.count} nulls</span>
                      <span
                        className={`text-[10px] px-1.5 py-0.5 rounded font-medium ${
                          detail.status === 'critical'
                            ? 'bg-rose-50 text-rose-700 border border-rose-200'
                            : detail.status === 'warning'
                            ? 'bg-amber-50 text-amber-700 border border-amber-200'
                            : 'bg-slate-100 text-slate-600 border border-slate-200'
                        }`}
                      >
                        {detail.percentage}%
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </Card>

            {/* Duplicates & Invalid Values Card */}
            <Card title="Anomalies & Integrity">
              <div className="space-y-3 text-xs">
                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200/80 flex justify-between items-center">
                  <div>
                    <div className="text-slate-500 text-xs">Duplicate observations</div>
                    <div className="text-sm font-semibold text-slate-900 tabular-nums mt-0.5">
                      {quality.duplicate_record_count} ({quality.duplicate_record_percentage}%)
                    </div>
                  </div>
                  <StatusBadge
                    status={quality.duplicate_record_count === 0 ? 'operational' : 'degraded'}
                    label={quality.duplicate_record_count === 0 ? 'Clean' : 'Duplicates'}
                    size="sm"
                    pulse={false}
                  />
                </div>

                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200/80 flex justify-between items-center">
                  <div>
                    <div className="text-slate-500 text-xs">Negative count values</div>
                    <div className="text-sm font-semibold text-slate-900 tabular-nums mt-0.5">
                      {Object.keys(quality.invalid_value_summary.negative_traffic_counts).length === 0
                        ? '0 Detected'
                        : `${Object.keys(quality.invalid_value_summary.negative_traffic_counts).length} Columns`}
                    </div>
                  </div>
                  <StatusBadge
                    status={Object.keys(quality.invalid_value_summary.negative_traffic_counts).length === 0 ? 'operational' : 'unhealthy'}
                    label={Object.keys(quality.invalid_value_summary.negative_traffic_counts).length === 0 ? 'Non-Negative' : 'Invalid'}
                    size="sm"
                    pulse={false}
                  />
                </div>

                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200/80 flex justify-between items-center">
                  <div>
                    <div className="text-slate-500 text-xs">Sampling interval</div>
                    <div className="text-sm font-semibold text-slate-900 mt-0.5">
                      {quality.timestamp_consistency.sampling_interval || 'Standard 15m'}
                    </div>
                  </div>
                  <span className="text-[11px] text-slate-500 tabular-nums font-mono">
                    {quality.timestamp_consistency.gap_occurrences} gaps
                  </span>
                </div>
              </div>
            </Card>

            {/* Recommendations & Remediation */}
            <Card title="Automated Remediation">
              <div className="space-y-2">
                {quality.recommendations.map((rec, idx) => (
                  <div
                    key={idx}
                    className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-700 flex items-start gap-2"
                  >
                    <CheckCircle2 className="w-3.5 h-3.5 text-[#167D83] shrink-0 mt-0.5" />
                    <span className="leading-relaxed">{rec}</span>
                  </div>
                ))}
              </div>
            </Card>
          </div>
        </div>
      )}

      {/* Section D: Interactive Dataset Preview Table */}
      {preview && (
        <Card
          title="Dataset Preview & Feature Columns"
          subtitle={`Displaying records for ${selectedDataset?.name || 'Selected Dataset'} • Total Rows: ${preview.total_rows.toLocaleString()}`}
          action={
            <form onSubmit={handleSearchSubmit} className="flex items-center gap-2">
              <div className="relative">
                <input
                  type="text"
                  placeholder="Filter records..."
                  value={previewSearch}
                  onChange={(e) => setPreviewSearch(e.target.value)}
                  className="bg-slate-50 border border-slate-200 rounded-lg pl-8 pr-3 py-1.5 text-xs font-mono text-slate-800 placeholder:text-slate-400 focus:outline-none focus:border-[#167D83] focus:ring-1 focus:ring-[#167D83]"
                />
                <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5" />
              </div>
              <button
                type="submit"
                className="px-2.5 py-1.5 rounded-lg text-xs font-mono bg-white text-slate-700 hover:bg-slate-50 border border-slate-200 shadow-xs"
              >
                Search
              </button>
            </form>
          }
        >
          {/* Column Data Types Banner */}
          <div className="flex flex-wrap gap-1.5 pb-4 mb-4 border-b border-slate-100">
            <span className="text-[10px] font-mono uppercase text-slate-500 self-center mr-1 font-semibold">
              Schema Dtypes:
            </span>
            {Object.entries(preview.data_types).map(([col, dtype]) => (
              <span
                key={col}
                className="text-[10px] font-mono px-2 py-0.5 rounded-md bg-slate-100 border border-slate-200 text-slate-700"
              >
                <span className="text-[#167D83] font-semibold">{col}:</span> {dtype}
              </span>
            ))}
          </div>

          {/* Table */}
          <div className="overflow-x-auto rounded-lg border border-slate-200 shadow-xs">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-slate-50 text-[11px] font-mono uppercase text-slate-600 tracking-wider border-b border-slate-200">
                  {preview.columns.map((col) => (
                    <th key={col} className="py-2.5 px-3.5 whitespace-nowrap">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 text-xs font-mono bg-white">
                {preview.rows.length > 0 ? (
                  preview.rows.map((row, rowIdx) => (
                    <tr key={rowIdx} className="hover:bg-slate-50/70 transition-colors">
                      {preview.columns.map((col) => (
                        <td key={col} className="py-2.5 px-3.5 text-slate-800 whitespace-nowrap">
                          {row[col] !== null && row[col] !== undefined ? String(row[col]) : (
                            <span className="text-slate-400 italic">null</span>
                          )}
                        </td>
                      ))}
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={preview.columns.length} className="text-center py-6 text-slate-500">
                      No records found matching search query.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Pagination Controls */}
          <div className="flex items-center justify-between pt-4 mt-2 text-xs font-mono text-slate-600">
            <div>
              Page <span className="text-slate-900 font-bold">{preview.page}</span> of{' '}
              <span className="text-slate-900 font-bold">{preview.total_pages}</span>
            </div>

            <div className="flex items-center gap-1.5">
              <button
                onClick={() => setPreviewPage((p) => Math.max(1, p - 1))}
                disabled={preview.page <= 1}
                className="p-1.5 rounded-md bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 disabled:opacity-40 shadow-xs"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button
                onClick={() => setPreviewPage((p) => Math.min(preview.total_pages, p + 1))}
                disabled={preview.page >= preview.total_pages}
                className="p-1.5 rounded-md bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 disabled:opacity-40 shadow-xs"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        </Card>
      )}
    </div>
  );
};
