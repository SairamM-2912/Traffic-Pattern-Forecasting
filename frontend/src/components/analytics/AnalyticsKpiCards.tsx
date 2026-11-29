import React from 'react';
import {
  TrendingUp,
  Activity,
  Layers,
  Clock,
  Car,
  Compass,
} from 'lucide-react';
import { AnalyticsOverview } from '../../api/analytics';

interface AnalyticsKpiCardsProps {
  overview: AnalyticsOverview | null;
  isLoading: boolean;
}

export const AnalyticsKpiCards: React.FC<AnalyticsKpiCardsProps> = ({
  overview,
  isLoading,
}) => {
  if (isLoading || !overview) {
    return (
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3">
        {[1, 2, 3, 4, 5, 6].map((i) => (
          <div
            key={i}
            className="bg-white border border-slate-200 rounded-lg p-3.5 animate-pulse space-y-2 shadow-xs"
          >
            <div className="h-3 w-20 bg-slate-100 rounded" />
            <div className="h-6 w-16 bg-slate-200 rounded" />
            <div className="h-2 w-24 bg-slate-100 rounded" />
          </div>
        ))}
      </div>
    );
  }

  const kpis = [
    {
      title: 'Observed Volume',
      value: overview.total_vehicles.toLocaleString(),
      subtext: `${overview.total_records.toLocaleString()} intervals`,
      icon: Activity,
      accent: 'text-[#167D83]',
    },
    {
      title: 'Peak Interval Surge',
      value: overview.peak_observation ? `${overview.peak_observation.total_vehicles} veh` : 'N/A',
      subtext: overview.peak_observation ? overview.peak_observation.timestamp.slice(11, 16) : 'No data',
      icon: TrendingUp,
      accent: 'text-[#D99A32]',
    },
    {
      title: 'Dominant Category',
      value: overview.dominant_vehicle_category || 'N/A',
      subtext: overview.dominant_vehicle_percentage ? `${overview.dominant_vehicle_percentage}% fleet share` : 'N/A',
      icon: Car,
      accent: 'text-indigo-600',
    },
    {
      title: 'Busiest Junction',
      value: overview.busiest_junction || 'N/A',
      subtext: `${overview.junctions_count} junctions`,
      icon: Layers,
      accent: 'text-[#167D83]',
    },
    {
      title: 'Peak Diurnal Hour',
      value: overview.busiest_hour !== null ? `${overview.busiest_hour.toString().padStart(2, '0')}:00` : 'N/A',
      subtext: 'Heaviest window',
      icon: Clock,
      accent: 'text-blue-600',
    },
    {
      title: 'Active Coverage',
      value: `${overview.total_days} Day(s)`,
      subtext: `${overview.cameras_count} cams • ${overview.directions_count} dirs`,
      icon: Compass,
      accent: 'text-emerald-700',
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3">
      {kpis.map((kpi, idx) => {
        const IconComponent = kpi.icon;
        return (
          <div
            key={idx}
            className="bg-white border border-slate-200 rounded-lg p-3.5 shadow-xs hover:border-slate-300 transition-colors"
          >
            <div className="flex items-center justify-between text-slate-500 mb-1">
              <span className="text-[11px] uppercase tracking-wider text-slate-500 truncate font-medium">
                {kpi.title}
              </span>
              <IconComponent className={`w-3.5 h-3.5 ${kpi.accent}`} />
            </div>
            <div className="text-xl font-bold tracking-tight text-slate-900 truncate tabular-nums">
              {kpi.value}
            </div>
            <div className="text-[11px] text-slate-500 mt-0.5 truncate">
              {kpi.subtext}
            </div>
          </div>
        );
      })}
    </div>
  );
};
