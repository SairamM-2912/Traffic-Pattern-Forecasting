import React from 'react';
import { LucideIcon } from 'lucide-react';

interface StatCardProps {
  title: string;
  value: string | number;
  subtext?: string;
  icon?: LucideIcon;
  badge?: React.ReactNode;
  accent?: 'cyan' | 'teal' | 'none';
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  subtext,
  icon: Icon,
  badge,
  accent = 'none',
}) => {
  const accentBorder =
    accent === 'cyan' || accent === 'teal'
      ? 'border-[#B8E0E3] hover:border-[#167D83]'
      : 'border-slate-200/90 hover:border-slate-300';

  const accentIcon =
    accent === 'cyan' || accent === 'teal'
      ? 'text-[#167D83] bg-[#E6F4F5]'
      : 'text-slate-600 bg-slate-100';

  return (
    <div
      className={`bg-white rounded-xl p-5 transition-all duration-200 border ${accentBorder} shadow-xs relative overflow-hidden group`}
    >
      <div className="flex items-start justify-between">
        <div className="space-y-1">
          <p className="text-xs font-medium uppercase tracking-wider text-slate-500">
            {title}
          </p>
          <div className="text-2xl font-bold tracking-tight text-slate-900 tabular-nums">
            {value}
          </div>
        </div>
        {Icon && (
          <div
            className={`p-2.5 rounded-lg border border-slate-200 transition-colors shadow-xs ${accentIcon}`}
          >
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>

      {(subtext || badge) && (
        <div className="mt-4 flex items-center justify-between pt-3 border-t border-slate-100 text-xs text-slate-500">
          <span>{subtext}</span>
          {badge && <div>{badge}</div>}
        </div>
      )}
    </div>
  );
};
