import React from 'react';
import { LucideIcon } from 'lucide-react';

interface EmptyStateProps {
  icon: LucideIcon;
  title: string;
  description: string;
  statusBadge?: React.ReactNode;
  specs?: Array<{ label: string; value: string }>;
  action?: React.ReactNode;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  icon: Icon,
  title,
  description,
  statusBadge,
  specs,
  action,
}) => {
  return (
    <div className="flex flex-col items-center justify-center p-8 sm:p-12 text-center rounded-xl border border-dashed border-slate-300 bg-slate-50/60 shadow-xs">
      <div className="w-14 h-14 rounded-2xl bg-white border border-slate-200 flex items-center justify-center text-[#167D83] mb-4 shadow-xs">
        <Icon className="w-7 h-7" />
      </div>

      <div className="flex items-center gap-2 mb-2">
        <h3 className="text-base font-semibold text-slate-900 font-sans tracking-tight">
          {title}
        </h3>
        {statusBadge}
      </div>

      <p className="text-sm text-slate-500 max-w-md leading-relaxed mb-6">
        {description}
      </p>

      {specs && specs.length > 0 && (
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 w-full max-w-lg mb-6">
          {specs.map((spec, idx) => (
            <div
              key={idx}
              className="px-3 py-2 rounded-lg bg-white border border-slate-200 text-left shadow-xs"
            >
              <div className="text-[10px] uppercase tracking-wider text-slate-500 font-medium">
                {spec.label}
              </div>
              <div className="text-xs font-mono font-semibold text-slate-800 truncate mt-0.5">
                {spec.value}
              </div>
            </div>
          ))}
        </div>
      )}

      {action && <div>{action}</div>}
    </div>
  );
};
