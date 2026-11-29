import React, { Suspense, lazy } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AppLayout } from './components/layout/AppLayout';
import { Loader2 } from 'lucide-react';

// Code-split routes via React.lazy for optimized bundle splitting & fast page loads
const LandingPage = lazy(() => import('./pages/LandingPage').then(m => ({ default: m.LandingPage })));
const OverviewPage = lazy(() => import('./pages/OverviewPage').then(m => ({ default: m.OverviewPage })));
const TrafficMapPage = lazy(() => import('./pages/TrafficMapPage').then(m => ({ default: m.TrafficMapPage })));
const ForecastingPage = lazy(() => import('./pages/ForecastingPage').then(m => ({ default: m.ForecastingPage })));
const ModelAnalysisPage = lazy(() => import('./pages/ModelAnalysisPage').then(m => ({ default: m.ModelAnalysisPage })));
const HistoricalPatternsPage = lazy(() => import('./pages/HistoricalPatternsPage').then(m => ({ default: m.HistoricalPatternsPage })));
const CongestionAlertsPage = lazy(() => import('./pages/CongestionAlertsPage').then(m => ({ default: m.CongestionAlertsPage })));
const DatasetManagementPage = lazy(() => import('./pages/DatasetManagementPage').then(m => ({ default: m.DatasetManagementPage })));
const PrivacyPolicyPage = lazy(() => import('./pages/PrivacyPolicyPage').then(m => ({ default: m.PrivacyPolicyPage })));
const TermsPage = lazy(() => import('./pages/TermsPage').then(m => ({ default: m.TermsPage })));
const NotFound = lazy(() => import('./pages/NotFound').then(m => ({ default: m.NotFound })));

// Professional enterprise suspense loader
const PageLoadingFallback: React.FC = () => (
  <div className="min-h-[50vh] flex flex-col items-center justify-center space-y-3">
    <div className="w-10 h-10 rounded-lg bg-white border border-slate-200 text-[#167D83] flex items-center justify-center shadow-xs">
      <Loader2 className="w-5 h-5 animate-spin text-[#167D83]" />
    </div>
    <span className="text-xs font-medium text-slate-500 tracking-wider">
      LOADING TELEMETRY MODULE...
    </span>
  </div>
);

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <Suspense fallback={<PageLoadingFallback />}>
        <Routes>
          {/* Public Standalone Landing Page */}
          <Route path="/landing" element={<LandingPage />} />

          {/* Operational Analytics Console Shell */}
          <Route path="/" element={<AppLayout />}>
            <Route index element={<OverviewPage />} />
            <Route path="overview" element={<OverviewPage />} />
            
            {/* Main Navigation Modules */}
            <Route path="traffic-map" element={<TrafficMapPage />} />
            <Route path="map" element={<Navigate to="/traffic-map" replace />} />
            
            <Route path="forecasting" element={<ForecastingPage />} />
            
            <Route path="model-analysis" element={<ModelAnalysisPage />} />
            <Route path="models" element={<Navigate to="/model-analysis" replace />} />
            
            <Route path="historical-patterns" element={<HistoricalPatternsPage />} />
            <Route path="history" element={<Navigate to="/historical-patterns" replace />} />
            
            <Route path="congestion-alerts" element={<CongestionAlertsPage />} />
            <Route path="alerts" element={<Navigate to="/congestion-alerts" replace />} />
            
            <Route path="dataset-management" element={<DatasetManagementPage />} />
            <Route path="datasets" element={<Navigate to="/dataset-management" replace />} />

            {/* Public Legal & Compliance Routes */}
            <Route path="privacy-policy" element={<PrivacyPolicyPage />} />
            <Route path="privacy" element={<Navigate to="/privacy-policy" replace />} />
            
            <Route path="terms-and-conditions" element={<TermsPage />} />
            <Route path="terms" element={<Navigate to="/terms-and-conditions" replace />} />
            
            {/* 404 Fallback */}
            <Route path="*" element={<NotFound />} />
          </Route>
        </Routes>
      </Suspense>
    </BrowserRouter>
  );
};

export default App;
