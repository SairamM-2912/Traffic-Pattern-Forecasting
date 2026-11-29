import React from 'react';
import {
  Filter,
  RotateCcw,
  RefreshCw,
  Download,
  Calendar,
  Layers,
  Compass,
  Car,
} from 'lucide-react';
import { AnalyticsFilters, getExportUrl } from '../../api/analytics';

interface AnalyticsFiltersBarProps {
  filters: AnalyticsFilters;
  onChange: (newFilters: AnalyticsFilters) => void;
  availableJunctions: string[];
  availableCameras: string[];
  availableDirections: string[];
  vehicleCategories: string[];
  availableDates: string[];
  isLoading: boolean;
  onRefresh: () => void;
}

export const AnalyticsFiltersBar: React.FC<AnalyticsFiltersBarProps> = ({
  filters,
  onChange,
  availableJunctions,
  availableCameras,
  availableDirections,
  vehicleCategories,
  availableDates,
  isLoading,
  onRefresh,
}) => {
  const handleReset = () => {
    onChange({
      dataset_id: filters.dataset_id || 'pune-traffic',
      junction: undefined,
      camera_id: undefined,
      direction: undefined,
      vehicle_category: undefined,
      start_date: undefined,
      end_date: undefined,
    });
  };

  const csvExportUrl = getExportUrl(filters, 'csv');
  const jsonExportUrl = getExportUrl(filters, 'json');

  return (
    <div className="bg-white border border-slate-200 rounded-lg p-4 shadow-xs space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-[#167D83]" />
          <span className="text-xs font-semibold text-slate-800 uppercase tracking-wider">
            Analytical Filters & Slicing
          </span>
          {isLoading && (
            <span className="inline-block w-2 h-2 rounded-full bg-[#167D83] animate-ping ml-1" />
          )}
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={onRefresh}
            disabled={isLoading}
            className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs font-medium text-slate-700 hover:text-slate-900 bg-slate-50 hover:bg-slate-100 transition-colors border border-slate-200 cursor-pointer"
            title="Refresh analytics data"
          >
            <RefreshCw className={`w-3.5 h-3.5 text-[#167D83] ${isLoading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>

          <button
            onClick={handleReset}
            className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs font-medium text-slate-600 hover:text-slate-900 hover:bg-slate-100 transition-colors cursor-pointer"
            title="Reset all filters"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Reset</span>
          </button>

          <a
            href={csvExportUrl}
            download
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-slate-100 text-slate-700 hover:bg-slate-200 border border-slate-200 transition-colors cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-slate-500" />
            <span>Export CSV</span>
          </a>

          <a
            href={jsonExportUrl}
            download
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-[#E6F4F5] text-[#167D83] hover:bg-[#d6eff1] border border-[#B8E0E3] transition-colors cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-[#167D83]" />
            <span>Export JSON</span>
          </a>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3">
        {/* Junction Filter */}
        <div className="space-y-1">
          <label className="text-xs font-medium text-slate-600 flex items-center gap-1">
            <Layers className="w-3.5 h-3.5 text-[#167D83]" />
            <span>Junction</span>
          </label>
          <select
            value={filters.junction || ''}
            onChange={(e) => onChange({ ...filters, junction: e.target.value || undefined })}
            className="w-full bg-slate-50 border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800 font-medium focus:outline-none focus:border-[#167D83] focus:bg-white"
          >
            <option value="">All Junctions ({availableJunctions.length})</option>
            {availableJunctions.map((j) => (
              <option key={j} value={j}>
                {j}
              </option>
            ))}
          </select>
        </div>

        {/* Camera Filter */}
        <div className="space-y-1">
          <label className="text-xs font-medium text-slate-600 flex items-center gap-1">
            <span>Camera ID</span>
          </label>
          <select
            value={filters.camera_id || ''}
            onChange={(e) => onChange({ ...filters, camera_id: e.target.value || undefined })}
            className="w-full bg-slate-50 border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800 font-medium focus:outline-none focus:border-[#167D83] focus:bg-white"
          >
            <option value="">All Cameras ({availableCameras.length})</option>
            {availableCameras.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>

        {/* Direction Filter */}
        <div className="space-y-1">
          <label className="text-xs font-medium text-slate-600 flex items-center gap-1">
            <Compass className="w-3.5 h-3.5 text-[#167D83]" />
            <span>Direction</span>
          </label>
          <select
            value={filters.direction || ''}
            onChange={(e) => onChange({ ...filters, direction: e.target.value || undefined })}
            className="w-full bg-slate-50 border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800 font-medium focus:outline-none focus:border-[#167D83] focus:bg-white"
          >
            <option value="">All Directions ({availableDirections.length})</option>
            {availableDirections.map((d) => (
              <option key={d} value={d}>
                {d}
              </option>
            ))}
          </select>
        </div>

        {/* Vehicle Category Filter */}
        <div className="space-y-1">
          <label className="text-xs font-medium text-slate-600 flex items-center gap-1">
            <Car className="w-3.5 h-3.5 text-[#167D83]" />
            <span>Vehicle Category</span>
          </label>
          <select
            value={filters.vehicle_category || ''}
            onChange={(e) => onChange({ ...filters, vehicle_category: e.target.value || undefined })}
            className="w-full bg-slate-50 border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800 font-medium focus:outline-none focus:border-[#167D83] focus:bg-white"
          >
            <option value="">All Categories ({vehicleCategories.length})</option>
            {vehicleCategories.map((v) => (
              <option key={v} value={v}>
                {v.replace('_', ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
              </option>
            ))}
          </select>
        </div>

        {/* Start Date */}
        <div className="space-y-1">
          <label className="text-xs font-medium text-slate-600 flex items-center gap-1">
            <Calendar className="w-3.5 h-3.5 text-[#167D83]" />
            <span>Start Date</span>
          </label>
          <select
            value={filters.start_date || ''}
            onChange={(e) => onChange({ ...filters, start_date: e.target.value || undefined })}
            className="w-full bg-slate-50 border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800 font-medium focus:outline-none focus:border-[#167D83] focus:bg-white"
          >
            <option value="">Earliest Observed</option>
            {availableDates.map((dt) => (
              <option key={dt} value={dt}>
                {dt}
              </option>
            ))}
          </select>
        </div>

        {/* End Date */}
        <div className="space-y-1">
          <label className="text-xs font-medium text-slate-600 flex items-center gap-1">
            <Calendar className="w-3.5 h-3.5 text-[#167D83]" />
            <span>End Date</span>
          </label>
          <select
            value={filters.end_date || ''}
            onChange={(e) => onChange({ ...filters, end_date: e.target.value || undefined })}
            className="w-full bg-slate-50 border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800 font-medium focus:outline-none focus:border-[#167D83] focus:bg-white"
          >
            <option value="">Latest Observed</option>
            {availableDates.map((dt) => (
              <option key={dt} value={dt}>
                {dt}
              </option>
            ))}
          </select>
        </div>
      </div>
    </div>
  );
};
