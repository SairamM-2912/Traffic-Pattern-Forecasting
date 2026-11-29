import React from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
} from 'recharts';
import { Layers, ShieldCheck, AlertTriangle } from 'lucide-react';
import { JunctionAnalysis } from '../../api/analytics';

interface JunctionComparisonChartProps {
  data: JunctionAnalysis | null;
  isLoading: boolean;
}

const CATEGORY_COLORS: Record<string, string> = {
  two_wheeler: '#167D83',
  car: '#172B3A',
  auto_rickshaw: '#4B83A6',
  bus: '#D99A32',
  truck: '#C94C4C',
};

export const JunctionComparisonChart: React.FC<JunctionComparisonChartProps> = ({
  data,
  isLoading,
}) => {
  if (isLoading || !data) {
    return (
      <div className="bg-white border border-slate-200/90 rounded-xl p-6 min-h-[380px] flex items-center justify-center shadow-xs">
        <div className="text-slate-500 font-mono text-xs flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-[#167D83] animate-ping" />
          <span>Loading junction telemetry and spatial distribution...</span>
        </div>
      </div>
    );
  }

  // Format observed junctions for bar chart
  const observedJunctions = data.junctions.filter((j) => j.is_observed);
  const chartData = observedJunctions.map((j) => {
    return {
      junction: j.junction_name,
      total_volume: j.total_volume,
      ...j.vehicle_breakdown,
    };
  });

  const categoryKeys = Object.keys(
    observedJunctions.find((j) => Object.keys(j.vehicle_breakdown).length > 0)?.vehicle_breakdown || {}
  );

  return (
    <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
        <div>
          <h3 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
            <Layers className="w-4 h-4 text-[#167D83]" />
            <span>Junction Traffic Comparison & Modal Distribution</span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Volumetric comparison and modal vehicle breakdown across Pune intersections.
          </p>
        </div>

        <div className="text-xs font-mono font-medium text-[#167D83] bg-[#E6F4F5] px-2.5 py-1 rounded-md border border-[#B8E0E3]">
          {data.total_junctions_observed} of {data.junctions.length} Junctions Observed
        </div>
      </div>

      {/* Chart */}
      <div className="h-[260px] w-full">
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
              <XAxis dataKey="junction" stroke="#64748B" tick={{ fontSize: 11, fontFamily: '"Neue Haas Grotesk Text Pro", "Neue Haas Grotesk", "Helvetica Neue", Helvetica, Arial, sans-serif', fill: '#64748B' }} />
              <YAxis stroke="#64748B" tick={{ fontSize: 11, fontFamily: '"Neue Haas Grotesk Text Pro", "Neue Haas Grotesk", "Helvetica Neue", Helvetica, Arial, sans-serif', fill: '#64748B' }} />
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
              {categoryKeys.length > 0 ? (
                categoryKeys.map((catKey) => (
                  <Bar
                    key={catKey}
                    dataKey={catKey}
                    name={catKey.replace('_', ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
                    stackId="a"
                    fill={CATEGORY_COLORS[catKey] || '#94a3b8'}
                  />
                ))
              ) : (
                <Bar dataKey="total_volume" name="Total Volume" fill="#167D83" />
              )}
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-full flex items-center justify-center text-slate-500 font-mono text-xs">
            No observed junction telemetry for current filter criteria.
          </div>
        )}
      </div>

      {/* Junction Coverage Table */}
      <div className="border border-slate-200 rounded-lg overflow-hidden shadow-xs">
        <div className="bg-slate-50 px-3.5 py-2.5 border-b border-slate-200 text-[11px] text-slate-700 font-semibold uppercase tracking-wider">
          Intersection Coverage & Camera Registry
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-slate-50/80 text-slate-500 border-b border-slate-200">
              <tr>
                <th className="px-3.5 py-2">Junction Name</th>
                <th className="px-3.5 py-2">Status</th>
                <th className="px-3.5 py-2">Total Volume</th>
                <th className="px-3.5 py-2">Volume Share</th>
                <th className="px-3.5 py-2">Cameras</th>
                <th className="px-3.5 py-2">Recorded Directions</th>
                <th className="px-3.5 py-2">Snapshots</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 bg-white">
              {data.junctions.map((j) => (
                <tr key={j.junction_name} className="hover:bg-slate-50/70 transition-colors">
                  <td className="px-3.5 py-2.5 font-semibold text-slate-900">
                    {j.junction_name}
                  </td>
                  <td className="px-3.5 py-2.5">
                    {j.is_observed ? (
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-medium bg-emerald-50 text-emerald-700 border border-emerald-200">
                        <ShieldCheck className="w-3 h-3 text-emerald-600" />
                        Observed
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-medium bg-slate-100 text-slate-600 border border-slate-200">
                        <AlertTriangle className="w-3 h-3 text-amber-500" />
                        Pending Records
                      </span>
                    )}
                  </td>
                  <td className="px-3.5 py-2.5 font-medium text-slate-800">
                    {j.is_observed ? j.total_volume.toLocaleString() : '—'}
                  </td>
                  <td className="px-3.5 py-2.5 text-[#167D83] font-semibold">
                    {j.is_observed ? `${j.percentage_of_total}%` : '—'}
                  </td>
                  <td className="px-3.5 py-2.5 text-slate-600">
                    {j.cameras.length > 0 ? j.cameras.join(', ') : 'None'}
                  </td>
                  <td className="px-3.5 py-2.5 text-slate-600">
                    {j.directions.length > 0 ? j.directions.join(', ') : 'None'}
                  </td>
                  <td className="px-3.5 py-2.5 text-slate-600">
                    {j.observation_count > 0 ? j.observation_count.toLocaleString() : '—'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
