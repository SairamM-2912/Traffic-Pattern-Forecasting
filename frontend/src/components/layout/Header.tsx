import React, { useState, useEffect } from 'react';
import { useLocation, Link } from 'react-router-dom';
import {
  Menu,
  RefreshCw,
  Clock,
  Server,
  Zap,
  Globe,
} from 'lucide-react';
import { StatusBadge } from '../common/StatusBadge';
import { NAVIGATION_ITEMS } from './Sidebar';
import { useSystemHealth } from '../../api/health';

interface HeaderProps {
  onToggleSidebar: () => void;
}

export const Header: React.FC<HeaderProps> = ({ onToggleSidebar }) => {
  const location = useLocation();
  const { data: health, loading, error, latencyMs, refetch } = useSystemHealth(15000);
  const [utcTime, setUtcTime] = useState<string>('');

  useEffect(() => {
    const updateTime = () => {
      const now = new Date();
      setUtcTime(
        now.toUTCString().replace('GMT', 'UTC')
      );
    };
    updateTime();
    const interval = setInterval(updateTime, 1000);
    return () => clearInterval(interval);
  }, []);

  const currentNav = NAVIGATION_ITEMS.find((item) => {
    if (item.path === '/overview') return location.pathname === '/' || location.pathname === '/overview';
    return location.pathname.startsWith(item.path);
  }) || { label: 'Operations' };

  return (
    <header className="sticky top-0 z-30 h-16 bg-white border-b border-slate-200 px-4 sm:px-6 flex items-center justify-between shadow-xs">
      {/* Left: Mobile Toggle & Breadcrumbs */}
      <div className="flex items-center gap-3">
        <button
          onClick={onToggleSidebar}
          className="lg:hidden p-2 rounded-md text-slate-600 hover:text-slate-900 hover:bg-slate-100 focus:outline-none"
          aria-label="Toggle Navigation"
        >
          <Menu className="w-5 h-5" />
        </button>

        <nav aria-label="Breadcrumb" className="flex items-center gap-2 text-xs">
          <span className="text-slate-500 font-medium">Platform</span>
          <span className="text-slate-300">/</span>
          <span className="text-slate-900 font-semibold">{currentNav.label}</span>
        </nav>
      </div>

      {/* Right: Telemetry & Controls */}
      <div className="flex items-center gap-2.5 sm:gap-3.5">
        {/* UTC Clock */}
        <div className="hidden xl:flex items-center gap-1.5 text-xs tabular-nums font-medium text-slate-600 px-2.5 py-1 rounded-md bg-slate-50 border border-slate-200">
          <Clock className="w-3.5 h-3.5 text-slate-400" />
          <span>{utcTime}</span>
        </div>

        {/* API Gateway Status */}
        <div className="flex items-center gap-2">
          {error ? (
            <div className="flex items-center gap-2">
              <StatusBadge status="offline" label="API Gateway Offline" size="sm" pulse={false} />
              <button
                onClick={() => refetch()}
                title="Retry connection"
                className="p-1.5 rounded-md text-rose-600 hover:text-rose-700 hover:bg-rose-50"
              >
                <RefreshCw className="w-3.5 h-3.5" />
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2 px-2.5 py-1 rounded-md bg-slate-50 border border-slate-200 text-xs">
              <Server className="w-3.5 h-3.5 text-slate-500" />
              <span className="text-slate-500 hidden sm:inline">Engine:</span>
              <StatusBadge
                status={health?.status === 'healthy' ? 'operational' : 'degraded'}
                label={health?.status === 'healthy' ? 'Online' : 'Degraded'}
                size="sm"
              />

              {latencyMs !== null && (
                <span className="text-slate-500 border-l border-slate-200 pl-2 hidden md:inline-flex items-center gap-1 tabular-nums font-medium text-[11px]">
                  <Zap className="w-3 h-3 text-[#167D83]" />
                  <span>{latencyMs}ms</span>
                </span>
              )}

              <button
                onClick={() => refetch()}
                disabled={loading}
                title="Refresh system status"
                className="p-1 rounded text-slate-400 hover:text-slate-700 hover:bg-slate-200/60 transition-colors disabled:opacity-50"
              >
                <RefreshCw className={`w-3 h-3 ${loading ? 'animate-spin' : ''}`} />
              </button>
            </div>
          )}
        </div>

        {/* Public Portal Link */}
        <Link
          to="/landing"
          className="hidden md:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium text-slate-700 bg-slate-50 hover:bg-slate-100 border border-slate-200 transition-colors"
        >
          <Globe className="w-3.5 h-3.5 text-slate-500" />
          <span>Product Overview</span>
        </Link>
      </div>
    </header>
  );
};
