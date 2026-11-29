import React from 'react';
import { Link } from 'react-router-dom';
import { Compass, ArrowLeft, MapPin, TrendingUp, AlertTriangle, Database } from 'lucide-react';
import { SEO } from '../components/common/SEO';

export const NotFound: React.FC = () => {
  return (
    <div className="min-h-[65vh] flex flex-col items-center justify-center text-center p-6 space-y-6 max-w-xl mx-auto">
      <SEO
        title="Page Not Found (404)"
        description="The requested TrafficSense AI module, route, or resource could not be found."
        noindex={true}
      />

      {/* 404 Badge */}
      <div className="w-20 h-20 rounded-2xl bg-white border border-slate-200 text-[#167D83] flex items-center justify-center shadow-card relative">
        <Compass className="w-10 h-10 animate-spin-slow text-[#167D83]" />
        <span className="absolute -bottom-2.5 px-2.5 py-0.5 rounded-full bg-[#E6F4F5] border border-[#B8E0E3] text-[10px] font-mono font-bold text-[#167D83]">
          STATUS 404
        </span>
      </div>

      <div className="space-y-2 pt-2">
        <h1 className="text-3xl sm:text-4xl font-bold tracking-tight text-slate-900">
          Module Unreachable
        </h1>
        <p className="text-sm text-slate-600 max-w-md mx-auto leading-relaxed">
          The requested traffic analytics endpoint or URL path does not exist in the active TrafficSense AI routing matrix.
        </p>
      </div>

      {/* Primary Recovery Button */}
      <Link
        to="/"
        className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-[#167D83] hover:bg-[#126469] text-white font-semibold text-xs transition-all shadow-xs"
      >
        <ArrowLeft className="w-4 h-4" />
        <span>Return to System Overview</span>
      </Link>

      {/* Quick Navigation Alternatives */}
      <div className="w-full pt-4 border-t border-slate-200 space-y-3">
        <span className="text-[11px] font-mono uppercase tracking-wider text-slate-500 font-medium">
          Or navigate to active operational modules
        </span>
        <div className="grid grid-cols-2 gap-2.5 text-left">
          <Link
            to="/traffic-map"
            className="p-3 rounded-xl bg-white hover:bg-slate-50 border border-slate-200 hover:border-[#167D83]/40 text-xs text-slate-700 hover:text-slate-900 transition-colors flex items-center gap-2 shadow-xs"
          >
            <MapPin className="w-4 h-4 text-[#167D83] shrink-0" />
            <span className="font-medium">Spatial Traffic Map</span>
          </Link>
          <Link
            to="/forecasting"
            className="p-3 rounded-xl bg-white hover:bg-slate-50 border border-slate-200 hover:border-[#167D83]/40 text-xs text-slate-700 hover:text-slate-900 transition-colors flex items-center gap-2 shadow-xs"
          >
            <TrendingUp className="w-4 h-4 text-[#4B83A6] shrink-0" />
            <span className="font-medium">Forecast Engine</span>
          </Link>
          <Link
            to="/congestion-alerts"
            className="p-3 rounded-xl bg-white hover:bg-slate-50 border border-slate-200 hover:border-[#167D83]/40 text-xs text-slate-700 hover:text-slate-900 transition-colors flex items-center gap-2 shadow-xs"
          >
            <AlertTriangle className="w-4 h-4 text-[#D99A32] shrink-0" />
            <span className="font-medium">Congestion Alerts</span>
          </Link>
          <Link
            to="/dataset-management"
            className="p-3 rounded-xl bg-white hover:bg-slate-50 border border-slate-200 hover:border-[#167D83]/40 text-xs text-slate-700 hover:text-slate-900 transition-colors flex items-center gap-2 shadow-xs"
          >
            <Database className="w-4 h-4 text-[#172B3A] shrink-0" />
            <span className="font-medium">Dataset Registry</span>
          </Link>
        </div>
      </div>
    </div>
  );
};
