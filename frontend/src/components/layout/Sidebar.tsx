import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  MapPin,
  TrendingUp,
  Cpu,
  History,
  AlertTriangle,
  Database,
  Radio,
  ChevronRight,
  Globe,
} from 'lucide-react';
import { NavItem } from '../../types/navigation';

export const NAVIGATION_ITEMS: NavItem[] = [
  {
    id: 'overview',
    label: 'Overview',
    path: '/overview',
    icon: LayoutDashboard,
    description: 'System health & operational telemetry',
  },
  {
    id: 'traffic-map',
    label: 'Traffic Map',
    path: '/traffic-map',
    icon: MapPin,
    description: 'Spatial corridor topology & sensors',
  },
  {
    id: 'forecasting',
    label: 'Forecasting',
    path: '/forecasting',
    icon: TrendingUp,
    badge: 'Multi-Horizon',
    description: 'Predictive flow & speed forecasts',
  },
  {
    id: 'model-analysis',
    label: 'Model Analysis',
    path: '/model-analysis',
    icon: Cpu,
    description: 'Residual diagnostics & MAE benchmarks',
  },
  {
    id: 'historical-patterns',
    label: 'Historical Patterns',
    path: '/historical-patterns',
    icon: History,
    description: 'Diurnal profiles & weekly seasonality',
  },
  {
    id: 'congestion-alerts',
    label: 'Congestion Alerts',
    path: '/congestion-alerts',
    icon: AlertTriangle,
    description: 'Threshold triggers & incident logs',
  },
  {
    id: 'dataset-management',
    label: 'Dataset Management',
    path: '/dataset-management',
    icon: Database,
    badge: 'Phase 2',
    description: 'Pune counts & spatial catalogs',
  },
];

interface SidebarProps {
  isOpen: boolean;
  onClose: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ isOpen, onClose }) => {
  return (
    <>
      {/* Mobile Backdrop */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-900/60 backdrop-blur-xs lg:hidden transition-opacity"
          onClick={onClose}
          aria-hidden="true"
        />
      )}

      {/* Sidebar Container */}
      <aside
        className={`fixed top-0 bottom-0 left-0 z-50 w-64 bg-[#172B3A] border-r border-[#243F54] flex flex-col transition-transform duration-200 ease-in-out lg:translate-x-0 ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        {/* Brand Header */}
        <div className="h-16 px-5 flex items-center gap-3 border-b border-[#243F54] bg-[#172B3A]">
          <div className="flex items-center justify-center w-8 h-8 rounded-lg bg-[#167D83] text-white shadow-xs">
            <Radio className="w-4 h-4 text-white" />
          </div>
          <div className="flex flex-col">
            <span className="text-sm font-bold tracking-tight text-white flex items-center gap-1.5">
              TrafficSense <span className="text-[10px] font-semibold px-1.5 py-0.2 rounded bg-[#243F54] text-teal-200">AI</span>
            </span>
            <span className="text-[11px] text-slate-400 font-medium">
              Transportation Intelligence
            </span>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
          <div className="px-3 pb-2 text-[10px] font-bold uppercase tracking-wider text-slate-400">
            Operations Console
          </div>

          {NAVIGATION_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.id}
                to={item.path}
                onClick={onClose}
                className={({ isActive }) =>
                  `group flex items-center justify-between px-3 h-9 rounded-md text-xs font-medium transition-colors ${
                    isActive
                      ? 'bg-[#167D83] text-white shadow-xs'
                      : 'text-slate-300 hover:text-white hover:bg-[#20374A]'
                  }`
                }
              >
                {({ isActive }) => (
                  <>
                    <div className="flex items-center gap-2.5 min-w-0">
                      <Icon
                        className={`w-4 h-4 shrink-0 transition-colors ${
                          isActive ? 'text-white' : 'text-slate-400 group-hover:text-slate-200'
                        }`}
                      />
                      <span className="truncate">{item.label}</span>
                    </div>

                    <div className="flex items-center gap-1.5 shrink-0">
                      {item.badge && (
                        <span
                          className={`text-[10px] px-1.5 py-0.5 rounded font-medium ${
                            isActive
                              ? 'bg-teal-900/60 text-teal-100 border border-teal-700/60'
                              : 'bg-[#243F54] text-slate-300'
                          }`}
                        >
                          {item.badge}
                        </span>
                      )}
                      {isActive && (
                        <ChevronRight className="w-3.5 h-3.5 text-white/80" />
                      )}
                    </div>
                  </>
                )}
              </NavLink>
            );
          })}

          <div className="pt-4 px-3 pb-1 text-[10px] font-bold uppercase tracking-wider text-slate-400">
            Public Website
          </div>
          <NavLink
            to="/landing"
            onClick={onClose}
            className={({ isActive }) =>
              `group flex items-center justify-between px-3 h-9 rounded-md text-xs font-medium transition-colors ${
                isActive
                  ? 'bg-[#167D83] text-white shadow-xs'
                  : 'text-slate-300 hover:text-white hover:bg-[#20374A]'
              }`
            }
          >
            <div className="flex items-center gap-2.5 min-w-0">
              <Globe className="w-4 h-4 text-slate-400 group-hover:text-slate-200 shrink-0" />
              <span className="truncate">Product Overview</span>
            </div>
            <span className="text-[10px] px-1.5 py-0.5 rounded font-medium bg-[#243F54] text-slate-300">
              Portal
            </span>
          </NavLink>
        </nav>

        {/* System Spec Footer */}
        <div className="p-3 border-t border-[#243F54] bg-[#142533] space-y-2.5">
          <div className="p-2.5 rounded-md bg-[#1B3243] border border-[#28485F] text-[11px]">
            <div className="flex items-center justify-between text-slate-300 mb-1">
              <span className="font-medium">Inference Engine</span>
              <span className="text-emerald-400 font-medium text-[10px] flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400"></span>
                Active
              </span>
            </div>
            <div className="text-slate-400 text-[10px] leading-snug">
              FastAPI ASGI • Pune Core (3 Chowks)
            </div>
          </div>
          <div className="flex items-center justify-between px-1 text-[11px] text-slate-400">
            <NavLink to="/privacy-policy" onClick={onClose} className="hover:text-white transition-colors">
              Privacy
            </NavLink>
            <span>•</span>
            <NavLink to="/terms-and-conditions" onClick={onClose} className="hover:text-white transition-colors">
              Terms
            </NavLink>
            <span>•</span>
            <span className="font-medium text-slate-400 tabular-nums">v1.0</span>
          </div>
        </div>
      </aside>
    </>
  );
};
