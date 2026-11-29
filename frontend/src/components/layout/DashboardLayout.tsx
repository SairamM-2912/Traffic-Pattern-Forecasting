import React, { useState } from 'react';
import { Outlet, Link } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { Activity, ShieldCheck, Terminal, Sliders } from 'lucide-react';
import { CookieConsentBanner } from '../common/CookieConsentBanner';
import { CookieSettingsModal } from '../common/CookieSettingsModal';

export const DashboardLayout: React.FC = () => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [cookieSettingsOpen, setCookieSettingsOpen] = useState(false);

  return (
    <div className="min-h-screen bg-[#F5F7FA] text-[#182A38] flex flex-col antialiased">
      {/* Sidebar Navigation */}
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      {/* Main Content Area */}
      <div className="lg:pl-64 flex flex-col flex-1 min-w-0">
        {/* Top Header */}
        <Header onToggleSidebar={() => setSidebarOpen((prev) => !prev)} />

        {/* Dynamic Route View */}
        <main id="main-content" className="flex-1 p-4 sm:p-6 lg:p-7 max-w-7xl w-full mx-auto" role="main">
          <Outlet />
        </main>

        {/* Sub-system Status & Legal Navigation Footer */}
        <footer className="border-t border-slate-200 bg-white px-4 sm:px-6 py-3.5 text-xs text-slate-500 flex flex-col md:flex-row items-center justify-between gap-3 shadow-xs">
          {/* Left: Operational telemetry info */}
          <div className="flex flex-wrap items-center gap-3">
            <span className="flex items-center gap-1.5 font-medium text-slate-700">
              <Terminal className="w-3.5 h-3.5 text-[#167D83]" />
              <span>TrafficSense Intelligence Core</span>
            </span>
            <span className="hidden sm:inline text-slate-300">•</span>
            <span className="hidden sm:flex items-center gap-1.5 text-slate-600 font-medium text-[11px]">
              <Activity className="w-3.5 h-3.5 text-emerald-600" />
              <span>Pune Heterogeneous Traffic Ingress Active</span>
            </span>
            <span className="hidden md:inline text-slate-300">•</span>
            <span className="flex items-center gap-1 text-slate-600 text-[11px]">
              <ShieldCheck className="w-3.5 h-3.5 text-[#167D83]" />
              <span>Enterprise Validated</span>
            </span>
          </div>

          {/* Right: Legal & Cookie Controls */}
          <div className="flex flex-wrap items-center gap-3 text-slate-500 text-[11px]">
            <Link
              to="/privacy-policy"
              className="hover:text-slate-800 transition-colors"
            >
              Privacy Policy
            </Link>
            <span className="text-slate-300">•</span>
            <Link
              to="/terms-and-conditions"
              className="hover:text-slate-800 transition-colors"
            >
              Terms of Use
            </Link>
            <span className="text-slate-300">•</span>
            <button
              onClick={() => setCookieSettingsOpen(true)}
              className="inline-flex items-center gap-1 hover:text-slate-800 transition-colors cursor-pointer"
              aria-label="Open cookie preferences modal"
            >
              <Sliders className="w-3 h-3 text-[#167D83]" />
              <span>Cookie Preferences</span>
            </button>
            <span className="text-slate-300">•</span>
            <span className="font-mono text-slate-400">v1.0.0</span>
          </div>
        </footer>
      </div>

      {/* Persistent Cookie Banner */}
      <CookieConsentBanner />

      {/* Granular Preferences Modal */}
      <CookieSettingsModal
        isOpen={cookieSettingsOpen}
        onClose={() => setCookieSettingsOpen(false)}
      />
    </div>
  );
};
