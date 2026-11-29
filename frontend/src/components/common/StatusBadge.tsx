import React from 'react';

export type StatusVariant =
  | 'operational'
  | 'ready'
  | 'healthy'
  | 'initialized'
  | 'deferred'
  | 'degraded'
  | 'offline'
  | 'unloaded'
  | 'processed'
  | 'uploaded'
  | 'pending_upload'
  | string;

interface StatusBadgeProps {
  status: string;
  label?: string;
  size?: 'sm' | 'md';
  pulse?: boolean;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({
  status,
  label,
  size = 'md',
  pulse = false,
}) => {
  const normalized = status.toLowerCase();

  let bgClass = 'bg-slate-100 text-slate-700 border-slate-200';
  let dotClass = 'bg-slate-500';

  if (['operational', 'healthy', 'ready', 'processed'].includes(normalized)) {
    bgClass = 'bg-emerald-50 text-emerald-800 border-emerald-200';
    dotClass = 'bg-emerald-600';
  } else if (['initialized', 'uploaded', 'standby'].includes(normalized)) {
    bgClass = 'bg-[#E6F4F5] text-[#167D83] border-[#B8E0E3]';
    dotClass = 'bg-[#167D83]';
  } else if (['degraded', 'warning', 'pending', 'pending_upload', 'deferred', 'unloaded'].includes(normalized)) {
    bgClass = 'bg-amber-50 text-amber-800 border-amber-200';
    dotClass = 'bg-amber-600';
  } else if (['offline', 'critical', 'unhealthy', 'failed'].includes(normalized)) {
    bgClass = 'bg-rose-50 text-rose-800 border-rose-200';
    dotClass = 'bg-rose-600';
  }

  const displayText =
    label ||
    status
      .replace(/_/g, ' ')
      .replace(/\b\w/g, (c) => c.toUpperCase());

  const sizeClasses = size === 'sm' ? 'px-2 py-0.5 text-[11px]' : 'px-2.5 py-1 text-xs';

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full font-medium border tabular-nums transition-colors ${bgClass} ${sizeClasses}`}
    >
      <span className="relative flex h-1.5 w-1.5">
        {pulse && (
          <span
            className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${dotClass}`}
          />
        )}
        <span className={`relative inline-flex rounded-full h-1.5 w-1.5 ${dotClass}`} />
      </span>
      <span>{displayText}</span>
    </span>
  );
};
