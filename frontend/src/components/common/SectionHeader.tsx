import React from 'react';

interface SectionHeaderProps {
  title: string;
  subtitle?: string;
  tag?: string;
  actions?: React.ReactNode;
}

export const SectionHeader: React.FC<SectionHeaderProps> = ({
  title,
  subtitle,
  tag,
  actions,
}) => {
  return (
    <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-6 gap-4 border-b border-slate-200 mb-6">
      <div className="space-y-1">
        <div className="flex items-center gap-2.5">
          <h1 className="text-xl md:text-2xl font-bold text-slate-900 tracking-tight">
            {title}
          </h1>
          {tag && (
            <span className="text-[11px] uppercase px-2 py-0.5 rounded-full border border-[#B8E0E3] bg-[#E6F4F5] text-[#167D83] font-semibold tracking-wider">
              {tag}
            </span>
          )}
        </div>
        {subtitle && (
          <p className="text-sm text-slate-500 max-w-2xl">
            {subtitle}
          </p>
        )}
      </div>

      {actions && <div className="flex items-center gap-3 shrink-0">{actions}</div>}
    </div>
  );
};
