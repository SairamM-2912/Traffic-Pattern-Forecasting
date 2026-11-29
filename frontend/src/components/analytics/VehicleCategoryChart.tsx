import React from 'react';
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
} from 'recharts';
import { Car } from 'lucide-react';
import { VehicleAnalysis } from '../../api/analytics';

interface VehicleCategoryChartProps {
  data: VehicleAnalysis | null;
  isLoading: boolean;
}

const CATEGORY_COLORS: Record<string, string> = {
  two_wheeler: '#167D83',
  car: '#172B3A',
  auto_rickshaw: '#4B83A6',
  bus: '#D99A32',
  truck: '#C94C4C',
};

const DEFAULT_PALETTE = ['#167D83', '#172B3A', '#4B83A6', '#D99A32', '#C94C4C', '#64748B'];

export const VehicleCategoryChart: React.FC<VehicleCategoryChartProps> = ({
  data,
  isLoading,
}) => {
  if (isLoading || !data) {
    return (
      <div className="bg-white border border-slate-200/90 rounded-xl p-6 min-h-[360px] flex items-center justify-center shadow-xs">
        <div className="text-slate-500 font-mono text-xs flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-[#167D83] animate-ping" />
          <span>Computing vehicle modal split and category contributions...</span>
        </div>
      </div>
    );
  }

  const pieData = data.categories.map((c, idx) => ({
    name: c.display_name,
    value: c.total_count,
    percentage: c.percentage,
    color: CATEGORY_COLORS[c.category] || DEFAULT_PALETTE[idx % DEFAULT_PALETTE.length],
  }));

  return (
    <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
        <div>
          <h3 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
            <Car className="w-4 h-4 text-[#167D83]" />
            <span>Vehicle Category Modal Split & Fleet Composition</span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Heterogeneous vehicle distribution across observed traffic streams.
          </p>
        </div>

        <div className="text-xs font-mono text-slate-700 bg-slate-100 px-2.5 py-1 rounded-md border border-slate-200">
          Total Fleet: <span className="text-[#167D83] font-bold">{data.total_vehicles.toLocaleString()}</span> veh
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 items-center">
        {/* Donut Chart */}
        <div className="h-[250px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={pieData}
                dataKey="value"
                nameKey="name"
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={95}
                paddingAngle={3}
              >
                {pieData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} stroke="#FFFFFF" strokeWidth={2} />
                ))}
              </Pie>
              <Tooltip
                formatter={(value: any, name: any, props: any) => [
                  `${Number(value).toLocaleString()} veh (${props.payload.percentage}%)`,
                  name,
                ]}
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
              <Legend
                wrapperStyle={{
                  fontSize: '11px',
                  fontFamily: '"Neue Haas Grotesk Text Pro", "Neue Haas Grotesk", "Helvetica Neue", Helvetica, Arial, sans-serif',
                  paddingTop: '8px',
                }}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Volume Bar Ranking */}
        <div className="h-[250px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={pieData}
              layout="vertical"
              margin={{ top: 10, right: 20, left: 20, bottom: 0 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" horizontal={false} />
              <XAxis type="number" stroke="#64748B" tick={{ fontSize: 11, fontFamily: '"Neue Haas Grotesk Text Pro", "Neue Haas Grotesk", "Helvetica Neue", Helvetica, Arial, sans-serif', fill: '#64748B' }} />
              <YAxis
                type="category"
                dataKey="name"
                stroke="#64748B"
                tick={{ fontSize: 11, fontFamily: '"Neue Haas Grotesk Text Pro", "Neue Haas Grotesk", "Helvetica Neue", Helvetica, Arial, sans-serif', fill: '#64748B' }}
                width={100}
              />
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
              <Bar dataKey="value" name="Volume" radius={[0, 4, 4, 0]}>
                {pieData.map((entry, index) => (
                  <Cell key={`bar-${index}`} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Breakdown Summary Chips */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 pt-1">
        {data.categories.map((c) => (
          <div
            key={c.category}
            className="bg-slate-50/80 border border-slate-200/80 rounded-lg p-2.5 flex flex-col justify-between"
          >
            <div className="text-[10px] text-slate-500 uppercase truncate font-medium">
              {c.display_name}
            </div>
            <div className="text-sm font-bold text-slate-900 mt-1 tabular-nums">
              {c.total_count.toLocaleString()}
            </div>
            <div className="text-[11px] font-medium text-[#167D83] mt-0.5 tabular-nums">
              {c.percentage}% share
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
