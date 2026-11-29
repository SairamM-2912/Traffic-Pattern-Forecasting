import React, { useState } from 'react';
import { Grid, Info } from 'lucide-react';
import { HeatmapData, HeatmapCell } from '../../api/analytics';

interface TrafficHeatmapGridProps {
  data: HeatmapData | null;
  isLoading: boolean;
}

export const TrafficHeatmapGrid: React.FC<TrafficHeatmapGridProps> = ({
  data,
  isLoading,
}) => {
  const [hoveredCell, setHoveredCell] = useState<HeatmapCell | null>(null);

  if (isLoading || !data) {
    return (
      <div className="bg-white border border-slate-200/90 rounded-xl p-6 min-h-[360px] flex items-center justify-center shadow-xs">
        <div className="text-slate-500 font-mono text-xs flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-[#167D83] animate-ping" />
          <span>Computing temporal density matrix (Hour × Date)...</span>
        </div>
      </div>
    );
  }

  // Cell color resolver based on dynamic intensity
  const getCellClasses = (cell: HeatmapCell) => {
    if (!cell.is_observed || cell.volume === null) {
      return 'bg-slate-100/90 border border-slate-200 text-slate-400';
    }
    switch (cell.intensity_level) {
      case 'low':
        return 'bg-emerald-50 border border-emerald-200/80 text-emerald-800 hover:bg-emerald-100';
      case 'moderate':
        return 'bg-[#E6F4F5] border border-[#B8E0E3] text-[#126469] hover:bg-[#d0ecef]';
      case 'high':
        return 'bg-amber-50 border border-amber-200 text-amber-900 hover:bg-amber-100';
      case 'severe':
        return 'bg-rose-50 border border-rose-200 text-rose-900 hover:bg-rose-100 font-semibold';
      default:
        return 'bg-slate-100 border border-slate-200 text-slate-600';
    }
  };

  return (
    <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
        <div>
          <h3 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
            <Grid className="w-4 h-4 text-[#167D83]" />
            <span>Temporal Traffic Intensity Heatmap (Hour vs Date)</span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Statistical distribution matrix across diurnal hours. Cell colors derive dynamically from dataset percentiles.
          </p>
        </div>

        {/* Legend */}
        <div className="flex flex-wrap items-center gap-3 text-[11px] text-slate-600">
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-slate-100 border border-slate-200" />
            <span>Unobserved</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-emerald-50 border border-emerald-200" />
            <span>Low (&lt;{Math.round(data.quartiles.p25)})</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-[#E6F4F5] border border-[#B8E0E3]" />
            <span>Moderate</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-amber-50 border border-amber-200" />
            <span>High</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-rose-50 border border-rose-200" />
            <span>Severe (&gt;={Math.round(data.quartiles.p75)})</span>
          </div>
        </div>
      </div>

      {/* Heatmap Grid */}
      <div className="overflow-x-auto pb-2">
        <div className="min-w-[760px] space-y-1.5">
          {/* Header Row: Hours */}
          <div className="flex items-center gap-1">
            <div className="w-24 text-[11px] text-slate-500 shrink-0 text-right pr-2 font-medium">
              Date \ Hour
            </div>
            <div className="flex-1 grid grid-cols-24 gap-1">
              {data.hours.map((hr) => (
                <div
                  key={hr}
                  className="text-center text-[10px] font-mono text-slate-500 truncate"
                  title={`${hr.toString().padStart(2, '0')}:00`}
                >
                  {hr}
                </div>
              ))}
            </div>
          </div>

          {/* Rows by Date */}
          {data.dates.map((d) => {
            const dateCells = data.cells.filter((c) => c.date === d);
            return (
              <div key={d} className="flex items-center gap-1">
                <div className="w-24 text-xs font-mono text-slate-700 shrink-0 text-right pr-2 truncate font-medium">
                  {d}
                </div>
                <div className="flex-1 grid grid-cols-24 gap-1">
                  {dateCells.map((cell) => (
                    <div
                      key={`${cell.date}-${cell.hour}`}
                      onMouseEnter={() => setHoveredCell(cell)}
                      onMouseLeave={() => setHoveredCell(null)}
                      className={`h-7 rounded cursor-pointer transition-all flex items-center justify-center text-[9px] font-mono font-medium ${getCellClasses(
                        cell
                      )}`}
                    >
                      {cell.volume !== null ? Math.round(cell.volume) : '—'}
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Hover Info Strip */}
      <div className="bg-slate-50 border border-slate-200 rounded-lg px-3.5 py-2.5 text-xs font-mono text-slate-700 min-h-[40px] flex items-center justify-between shadow-xs">
        {hoveredCell ? (
          <div className="flex items-center gap-4">
            <span className="text-[#167D83] font-bold">
              {hoveredCell.date} at {hoveredCell.label}
            </span>
            <span>
              Observed Volume:{' '}
              <strong className="text-slate-900">
                {hoveredCell.volume !== null ? `${hoveredCell.volume.toLocaleString()} veh` : 'Unobserved Interval'}
              </strong>
            </span>
            <span className="capitalize text-slate-600">
              Intensity: <strong className="text-slate-900">{hoveredCell.intensity_level}</strong>
            </span>
          </div>
        ) : (
          <div className="text-slate-500 flex items-center gap-1.5">
            <Info className="w-3.5 h-3.5 text-[#167D83]" />
            <span>Hover over any hour cell to inspect snapshot intensity and exact counts.</span>
          </div>
        )}

        <div className="text-[11px] font-mono text-slate-500">
          Thresholds: P25: {Math.round(data.quartiles.p25)} • P50: {Math.round(data.quartiles.p50)} • P75: {Math.round(data.quartiles.p75)}
        </div>
      </div>
    </div>
  );
};
