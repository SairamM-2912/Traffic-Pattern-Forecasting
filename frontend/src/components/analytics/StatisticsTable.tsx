import React from 'react';
import { Calculator, AlertCircle } from 'lucide-react';
import { StatisticalAnalysis } from '../../api/analytics';

interface StatisticsTableProps {
  data: StatisticalAnalysis | null;
  isLoading: boolean;
}

export const StatisticsTable: React.FC<StatisticsTableProps> = ({ data, isLoading }) => {
  if (isLoading || !data) {
    return (
      <div className="bg-white border border-slate-200/90 rounded-xl p-6 min-h-[360px] flex items-center justify-center shadow-xs">
        <div className="text-slate-500 font-mono text-xs flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-[#167D83] animate-ping" />
          <span>Computing descriptive distributions and Pearson correlation matrix...</span>
        </div>
      </div>
    );
  }

  const metricKeys = Object.keys(data.metrics);

  const getCorrelationColor = (val: number) => {
    if (val === 1) return 'bg-[#E6F4F5] text-[#126469] font-bold';
    if (val > 0.7) return 'bg-teal-50 text-teal-800 font-semibold';
    if (val > 0.4) return 'bg-slate-50 text-slate-700';
    if (val < -0.3) return 'bg-rose-50 text-rose-800';
    return 'bg-transparent text-slate-500';
  };

  return (
    <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
        <div>
          <h3 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
            <Calculator className="w-4 h-4 text-[#167D83]" />
            <span>Descriptive Statistics & Inter-Modal Correlation</span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Non-parametric percentiles, variance metrics, and concurrent volume correlation coefficients.
          </p>
        </div>

        <div className="text-xs text-slate-600 bg-slate-100 px-2.5 py-1 rounded-md border border-slate-200 tabular-nums">
          Sample Size: <span className="text-slate-900 font-bold">{data.sample_size}</span> intervals
        </div>
      </div>

      {/* Descriptive Statistics Table */}
      <div className="space-y-2">
        <div className="text-xs text-slate-700 font-semibold uppercase tracking-wider">
          Distribution Metrics (Interval Level)
        </div>
        <div className="border border-slate-200 rounded-lg overflow-x-auto shadow-xs">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-slate-50 text-slate-500 border-b border-slate-200">
              <tr>
                <th className="px-3.5 py-2.5">Variable</th>
                <th className="px-3.5 py-2.5 text-right">Mean</th>
                <th className="px-3.5 py-2.5 text-right">Median</th>
                <th className="px-3.5 py-2.5 text-right">Std Dev</th>
                <th className="px-3.5 py-2.5 text-right">Min</th>
                <th className="px-3.5 py-2.5 text-right">Max</th>
                <th className="px-3.5 py-2.5 text-right">Q1 (25%)</th>
                <th className="px-3.5 py-2.5 text-right">Q3 (75%)</th>
                <th className="px-3.5 py-2.5 text-right">IQR</th>
                <th className="px-3.5 py-2.5 text-right">Skewness</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 bg-white">
              {metricKeys.map((k) => {
                const m = data.metrics[k];
                const displayName = k === 'total_vehicles' ? 'Total Vehicles (Agg)' : k.replace('_', ' ').replace(/\b\w/g, (l) => l.toUpperCase());
                return (
                  <tr key={k} className="hover:bg-slate-50/70 transition-colors">
                    <td className="px-3.5 py-2.5 font-semibold text-slate-900">{displayName}</td>
                    <td className="px-3.5 py-2.5 text-right text-[#167D83] font-bold">{m.mean}</td>
                    <td className="px-3.5 py-2.5 text-right text-slate-800">{m.median}</td>
                    <td className="px-3.5 py-2.5 text-right text-slate-500">{m.std}</td>
                    <td className="px-3.5 py-2.5 text-right text-slate-500">{m.min}</td>
                    <td className="px-3.5 py-2.5 text-right text-slate-800">{m.max}</td>
                    <td className="px-3.5 py-2.5 text-right text-slate-500">{m.q1}</td>
                    <td className="px-3.5 py-2.5 text-right text-slate-500">{m.q3}</td>
                    <td className="px-3.5 py-2.5 text-right text-[#4B83A6] font-semibold">{m.iqr}</td>
                    <td className="px-3.5 py-2.5 text-right text-slate-500">{m.skewness}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Correlation Matrix */}
      {data.correlation_columns.length > 0 && (
        <div className="space-y-2">
          <div className="text-xs text-slate-700 font-semibold uppercase tracking-wider">
            Vehicle Category Pearson Correlation Matrix
          </div>
          <div className="border border-slate-200 rounded-lg overflow-x-auto shadow-xs">
            <table className="w-full text-center text-xs font-mono">
              <thead className="bg-slate-50 text-slate-500 border-b border-slate-200">
                <tr>
                  <th className="px-3.5 py-2.5 text-left">Category</th>
                  {data.correlation_columns.map((c) => (
                    <th key={c} className="px-3.5 py-2.5 uppercase truncate max-w-[100px]">
                      {c.replace('_', ' ')}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 bg-white">
                {data.correlation_columns.map((rowCat, rIdx) => (
                  <tr key={rowCat} className="hover:bg-slate-50/70 transition-colors">
                    <td className="px-3.5 py-2.5 text-left font-medium text-slate-700">
                      {rowCat.replace('_', ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
                    </td>
                    {data.correlation_matrix[rIdx]?.map((val, cIdx) => (
                      <td
                        key={cIdx}
                        className={`px-3.5 py-2.5 border border-slate-100 ${getCorrelationColor(val)}`}
                      >
                        {val.toFixed(2)}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Mandatory Statistical Disclaimer Callout */}
      <div className="bg-slate-50 border border-slate-200 rounded-lg p-3.5 flex items-start gap-3">
        <AlertCircle className="w-4 h-4 text-[#167D83] shrink-0 mt-0.5" />
        <div className="text-xs text-slate-600 leading-relaxed">
          {data.disclaimer}
        </div>
      </div>
    </div>
  );
};
