import React from 'react';
import {
  ResponsiveContainer,
  ComposedChart,
  Bar,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
} from 'recharts';
import { Calendar, AlertCircle } from 'lucide-react';
import { DailyAnalysis } from '../../api/analytics';

interface DailyChartProps {
  data: DailyAnalysis | null;
  isLoading: boolean;
}

export const DailyChart: React.FC<DailyChartProps> = ({ data, isLoading }) => {
  if (isLoading || !data) {
    return (
      <div className="bg-white border border-slate-200/90 rounded-xl p-6 min-h-[360px] flex items-center justify-center shadow-xs">
        <div className="text-slate-500 font-mono text-xs flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-[#167D83] animate-ping" />
          <span>Computing daily traffic aggregates across observed dates...</span>
        </div>
      </div>
    );
  }

  const chartData = data.daily_data.map((d) => ({
    date: d.date,
    day_label: `${d.date} (${d.day_name.slice(0, 3)})`,
    total_volume: d.total_volume,
    average_interval: d.average_interval_volume,
    intervals_count: d.intervals_count,
  }));

  return (
    <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
        <div>
          <h3 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
            <Calendar className="w-4 h-4 text-[#167D83]" />
            <span>Daily Observed Traffic Volume & Interval Intensity</span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Total volume recorded per calendar date alongside average interval flow rate.
          </p>
        </div>

        <div className="text-xs font-medium text-slate-600 bg-slate-100 px-2.5 py-1 rounded-md border border-slate-200 tabular-nums">
          {data.total_dates} Date(s) Analyzed
        </div>
      </div>

      {/* Daily comparison summary bar */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
        <div className="bg-slate-50/70 border border-slate-200/80 rounded-lg p-2.5">
          <div className="text-[10px] text-slate-500 uppercase tracking-wider font-medium">Busiest Date</div>
          <div className="text-xs font-bold text-slate-900 truncate mt-0.5 tabular-nums">
            {data.busiest_date ? `${data.busiest_date} (${data.busiest_date_volume?.toLocaleString()} veh)` : 'N/A'}
          </div>
        </div>

        <div className="bg-slate-50/70 border border-slate-200/80 rounded-lg p-2.5">
          <div className="text-[10px] text-slate-500 uppercase tracking-wider font-medium">Quietest Date</div>
          <div className="text-xs font-bold text-slate-900 truncate mt-0.5 tabular-nums">
            {data.quietest_date ? `${data.quietest_date} (${data.quietest_date_volume?.toLocaleString()} veh)` : 'N/A'}
          </div>
        </div>

        <div className="bg-slate-50/70 border border-slate-200/80 rounded-lg p-2.5">
          <div className="text-[10px] text-slate-500 uppercase tracking-wider font-medium">Weekday Average</div>
          <div className="text-xs font-bold text-[#167D83] mt-0.5 tabular-nums">
            {data.weekday_avg_volume !== null ? `${data.weekday_avg_volume.toLocaleString()} veh` : 'No weekday data'}
          </div>
        </div>

        <div className="bg-slate-50/70 border border-slate-200/80 rounded-lg p-2.5">
          <div className="text-[10px] text-slate-500 uppercase tracking-wider font-medium">Weekend Average</div>
          <div className="text-xs font-bold text-slate-800 mt-0.5 tabular-nums">
            {data.weekend_avg_volume !== null ? `${data.weekend_avg_volume.toLocaleString()} veh` : 'No weekend data'}
          </div>
        </div>
      </div>

      {/* Chart */}
      <div className="h-[280px] w-full pt-2">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
            <XAxis dataKey="day_label" stroke="#64748B" tick={{ fontSize: 11, fontFamily: '"Neue Haas Grotesk Text Pro", "Neue Haas Grotesk", "Helvetica Neue", Helvetica, Arial, sans-serif', fill: '#64748B' }} />
            <YAxis yAxisId="left" stroke="#64748B" tick={{ fontSize: 11, fontFamily: '"Neue Haas Grotesk Text Pro", "Neue Haas Grotesk", "Helvetica Neue", Helvetica, Arial, sans-serif', fill: '#64748B' }} />
            <YAxis yAxisId="right" orientation="right" stroke="#167D83" tick={{ fontSize: 11, fontFamily: '"Neue Haas Grotesk Text Pro", "Neue Haas Grotesk", "Helvetica Neue", Helvetica, Arial, sans-serif', fill: '#167D83' }} />
            <Tooltip
              contentStyle={{
                backgroundColor: '#FFFFFF',
                borderColor: '#E2E8F0',
                borderRadius: '0.5rem',
                fontSize: '12px',
                fontFamily: '"Neue Haas Grotesk Text Pro", "Neue Haas Grotesk", "Helvetica Neue", Helvetica, Arial, sans-serif',
                boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
                color: '#0F172A',
              }}
            />
            <Legend wrapperStyle={{ fontSize: '11px', fontFamily: '"Neue Haas Grotesk Text Pro", "Neue Haas Grotesk", "Helvetica Neue", Helvetica, Arial, sans-serif', paddingTop: '8px' }} />
            <Bar
              yAxisId="left"
              dataKey="total_volume"
              name="Total Daily Volume"
              fill="#167D83"
              radius={[4, 4, 0, 0]}
              maxBarSize={48}
            />
            <Line
              yAxisId="right"
              type="monotone"
              dataKey="average_interval"
              name="Avg Flow / Interval"
              stroke="#172B3A"
              strokeWidth={2}
              dot={{ r: 4, fill: '#172B3A' }}
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>

      <div className="flex items-center gap-2 text-[11px] text-slate-600 bg-slate-50 px-3 py-2 rounded-lg border border-slate-200">
        <AlertCircle className="w-3.5 h-3.5 text-[#167D83] shrink-0" />
        <span>{data.coverage_note}</span>
      </div>
    </div>
  );
};
