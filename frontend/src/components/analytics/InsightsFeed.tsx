import React from 'react';
import {
  Sparkles,
  AlertTriangle,
  Info,
  CheckCircle,
  TrendingUp,
  Layers,
  Car,
  Compass,
} from 'lucide-react';
import { InsightsResponse, InsightItem } from '../../api/analytics';

interface InsightsFeedProps {
  data: InsightsResponse | null;
  isLoading: boolean;
}

export const InsightsFeed: React.FC<InsightsFeedProps> = ({ data, isLoading }) => {
  if (isLoading || !data) {
    return (
      <div className="bg-white border border-slate-200/90 rounded-xl p-6 min-h-[160px] flex items-center justify-center shadow-xs">
        <div className="text-slate-500 font-mono text-xs flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-[#167D83] animate-ping" />
          <span>Evaluating rule-derived empirical insights from observed telemetry...</span>
        </div>
      </div>
    );
  }

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case 'peak_hours':
        return TrendingUp;
      case 'modal_split':
        return Car;
      case 'junction_flow':
        return Layers;
      case 'directional':
        return Compass;
      default:
        return Info;
    }
  };

  const getSeverityBadge = (severity: string) => {
    switch (severity) {
      case 'warning':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono font-medium bg-amber-50 text-amber-700 border border-amber-200">
            <AlertTriangle className="w-3 h-3 text-amber-500" />
            Advisory
          </span>
        );
      case 'positive':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono font-medium bg-emerald-50 text-emerald-700 border border-emerald-200">
            <CheckCircle className="w-3 h-3 text-emerald-500" />
            Empirical Fact
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono font-medium bg-[#E6F4F5] text-[#126469] border border-[#B8E0E3]">
            <Info className="w-3 h-3 text-[#167D83]" />
            Observation
          </span>
        );
    }
  };

  return (
    <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs space-y-4">
      <div className="flex items-center justify-between border-b border-slate-100 pb-3">
        <div className="flex items-center gap-2">
          <Sparkles className="w-4 h-4 text-[#167D83]" />
          <h3 className="text-sm font-semibold text-slate-900">
            Automated Empirical Pattern Insights
          </h3>
        </div>
        <div className="text-[11px] text-slate-500">
          Generated from authentic telemetry • Statistical rule engine
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
        {data.insights.map((item: InsightItem) => {
          const IconComp = getCategoryIcon(item.category);
          return (
            <div
              key={item.id}
              className="bg-slate-50/70 border border-slate-200/80 rounded-lg p-3.5 space-y-2 flex flex-col justify-between hover:border-[#167D83]/40 transition-colors shadow-xs"
            >
              <div className="space-y-1.5">
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-1.5 min-w-0">
                    <IconComp className="w-3.5 h-3.5 text-[#167D83] shrink-0" />
                    <span className="text-xs font-semibold text-slate-900 truncate">
                      {item.title}
                    </span>
                  </div>
                  {getSeverityBadge(item.severity)}
                </div>

                <p className="text-xs text-slate-600 leading-relaxed">
                  {item.description}
                </p>
              </div>

              <div className="pt-2 border-t border-slate-200/80 flex items-center justify-between text-[11px]">
                <span className="text-slate-500">Key Metric:</span>
                <span className="text-[#167D83] font-bold tabular-nums">{item.metric_value}</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
