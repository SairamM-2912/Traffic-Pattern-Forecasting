import React, { useState } from 'react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
} from 'recharts';
import { Clock, TrendingUp, Sun, Moon } from 'lucide-react';
import { HourlyAnalysis } from '../../api/analytics';

interface HourlyChartProps {
  data: HourlyAnalysis | null;
  isLoading: boolean;
}

const CATEGORY_COLORS: Record<string, string> = {
  two_wheeler: '#167D83',
  car: '#4B83A6',
  auto_rickshaw: '#D99A32',
  bus: '#7C3AED',
  truck: '#C94C4C',
};

export const HourlyChart: React.FC<HourlyChartProps> = ({ data, isLoading }) => {
  const [viewMode, setViewMode] = useState<'profile' | 'categories'>('profile');

  if (isLoading || !data) {
    return (
      <div className="bg-white border border-slate-200 rounded-lg p-5 min-h-[380px] flex items-center justify-center shadow-xs">
        <div className="text-slate-500 font-mono text-xs animate-pulse">
          Computing diurnal hourly metrics across active observation intervals...
        </div>
      </div>
    );
  }

  // Flatten category breakdown for chart
  const formattedData = data.hourly_data.map((d) => {
    return {
      hour: d.label,
      average_volume: d.average_volume,
      median_volume: d.median_volume,
      total_volume: d.total_volume,
      is_observed: d.is_observed,
      ...d.category_breakdown,
    };
  });

  const categoryKeys = Object.keys(data.hourly_data[0]?.category_breakdown || {});

  return (
    <div className="bg-white border border-slate-200 rounded-lg p-5 shadow-xs space-y-4">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
        <div>
          <h3 className="text-sm font-semibold text-slate-900 tracking-tight flex items-center gap-2">
            <Clock className="w-4 h-4 text-[#167D83]" />
            <span>Diurnal Hourly Traffic Flow Distribution</span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Hourly profile across observation window (7:00 AM - 10:00 PM)
          </p>
        </div>

        <div className="flex items-center gap-1.5 bg-slate-100 p-0.5 rounded-md">
          <button
            onClick={() => setViewMode('profile')}
            className={`px-2.5 py-1 rounded text-xs font-medium transition-colors cursor-pointer ${
              viewMode === 'profile'
                ? 'bg-white text-slate-900 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Flow Profile
          </button>
          <button
            onClick={() => setViewMode('categories')}
            className={`px-2.5 py-1 rounded text-xs font-medium transition-colors cursor-pointer ${
              viewMode === 'categories'
                ? 'bg-white text-slate-900 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Category Split
          </button>
        </div>
      </div>

      {/* Peak hour diagnostic badges */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
        <div className="bg-slate-50 border border-slate-200 rounded-md p-2.5 flex items-center gap-2.5">
          <TrendingUp className="w-4 h-4 text-[#D99A32] shrink-0" />
          <div className="truncate">
            <div className="text-[10px] text-slate-500 uppercase font-medium">Peak Observed Hour</div>
            <div className="text-xs font-bold text-slate-900 tabular-nums">
              {data.peak_hour !== null ? `${data.peak_hour.toString().padStart(2, '0')}:00 (${data.peak_hour_volume} veh)` : 'N/A'}
            </div>
          </div>
        </div>

        <div className="bg-slate-50 border border-slate-200 rounded-md p-2.5 flex items-center gap-2.5">
          <Sun className="w-4 h-4 text-[#167D83] shrink-0" />
          <div className="truncate">
            <div className="text-[10px] text-slate-500 uppercase font-medium">Morning Peak (07–11)</div>
            <div className="text-xs font-bold text-slate-900 tabular-nums">
              {data.am_peak_hour !== null ? `${data.am_peak_hour.toString().padStart(2, '0')}:00` : 'Unobserved'}
            </div>
          </div>
        </div>

        <div className="bg-slate-50 border border-slate-200 rounded-md p-2.5 flex items-center gap-2.5">
          <Moon className="w-4 h-4 text-indigo-600 shrink-0" />
          <div className="truncate">
            <div className="text-[10px] text-slate-500 uppercase font-medium">Evening Peak (16–20)</div>
            <div className="text-xs font-bold text-slate-900 tabular-nums">
              {data.pm_peak_hour !== null ? `${data.pm_peak_hour.toString().padStart(2, '0')}:00` : 'Unobserved'}
            </div>
          </div>
        </div>

        <div className="bg-slate-50 border border-slate-200 rounded-md p-2.5 flex items-center gap-2.5">
          <Clock className="w-4 h-4 text-emerald-700 shrink-0" />
          <div className="truncate">
            <div className="text-[10px] text-slate-500 uppercase font-medium">Mean Active Hourly Rate</div>
            <div className="text-xs font-bold text-slate-900 tabular-nums">
              {data.average_hourly_volume} veh/int
            </div>
          </div>
        </div>
      </div>

      {/* Chart */}
      <div className="h-[280px] w-full pt-2">
        <ResponsiveContainer width="100%" height="100%">
          {viewMode === 'profile' ? (
            <AreaChart data={formattedData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <defs>
                <linearGradient id="hourlyAvgGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#167D83" stopOpacity={0.2} />
                  <stop offset="95%" stopColor="#167D83" stopOpacity={0.0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis dataKey="hour" stroke="#94A3B8" tick={{ fontSize: 11, fill: '#64748B' }} />
              <YAxis stroke="#94A3B8" tick={{ fontSize: 11, fill: '#64748B' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#FFFFFF',
                  borderColor: '#CBD5E1',
                  borderRadius: '0.375rem',
                  fontSize: '12px',
                  color: '#0F172A',
                  boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.08)',
                }}
              />
              <Area
                type="monotone"
                dataKey="average_volume"
                name="Average Interval Volume"
                stroke="#167D83"
                strokeWidth={2}
                fillOpacity={1}
                fill="url(#hourlyAvgGrad)"
              />
              <Line
                type="monotone"
                dataKey="median_volume"
                name="Median Interval Volume"
                stroke="#182A38"
                strokeWidth={2}
                strokeDasharray="4 4"
                dot={false}
              />
              <Legend
                wrapperStyle={{
                  fontSize: '11px',
                  paddingTop: '8px',
                }}
              />
            </AreaChart>
          ) : (
            <LineChart data={formattedData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis dataKey="hour" stroke="#94A3B8" tick={{ fontSize: 11, fill: '#64748B' }} />
              <YAxis stroke="#94A3B8" tick={{ fontSize: 11, fill: '#64748B' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#FFFFFF',
                  borderColor: '#CBD5E1',
                  borderRadius: '0.375rem',
                  fontSize: '12px',
                  color: '#0F172A',
                  boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.08)',
                }}
              />
              <Legend
                wrapperStyle={{
                  fontSize: '11px',
                  paddingTop: '8px',
                }}
              />
              {categoryKeys.map((catKey) => (
                <Line
                  key={catKey}
                  type="monotone"
                  dataKey={catKey}
                  name={catKey.replace('_', ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
                  stroke={CATEGORY_COLORS[catKey] || '#94a3b8'}
                  strokeWidth={2}
                  dot={{ r: 3 }}
                />
              ))}
            </LineChart>
          )}
        </ResponsiveContainer>
      </div>
    </div>
  );
};
