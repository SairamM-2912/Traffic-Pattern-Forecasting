import React from 'react';
import { Link } from 'react-router-dom';
import {
  TrendingUp,
  MapPin,
  AlertTriangle,
  Cpu,
  Layers,
  Database,
  ArrowRight,
  Radio,
} from 'lucide-react';
import { SEO } from '../components/common/SEO';

export const LandingPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-[#F5F7FA] text-[#182A38] flex flex-col antialiased selection:bg-[#167D83]/20 selection:text-[#167D83]">
      <SEO
        title="Transportation Intelligence & Forecasting Platform"
        description="TrafficSense AI is a predictive traffic pattern analysis and machine learning forecasting platform for urban corridor management."
      />

      {/* Public Top Navbar */}
      <header className="sticky top-0 z-40 bg-white/95 backdrop-blur-xs border-b border-slate-200 shadow-xs">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-[#167D83] text-white flex items-center justify-center shadow-xs">
              <Radio className="w-4 h-4 text-white" />
            </div>
            <span className="text-base font-bold tracking-tight text-slate-900">
              TrafficSense <span className="text-xs font-mono px-1.5 py-0.5 rounded bg-slate-100 text-[#167D83] border border-slate-200">AI</span>
            </span>
          </div>

          <nav className="hidden md:flex items-center gap-6 text-xs font-medium text-slate-600">
            <a href="#capabilities" className="hover:text-[#167D83] transition-colors">Capabilities</a>
            <a href="#models" className="hover:text-[#167D83] transition-colors">ML Models</a>
            <a href="#corridors" className="hover:text-[#167D83] transition-colors">Pune Corridors</a>
            <a href="#architecture" className="hover:text-[#167D83] transition-colors">Architecture</a>
          </nav>

          <div className="flex items-center gap-3">
            <Link
              to="/overview"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-md bg-[#167D83] hover:bg-[#126469] text-white text-xs font-semibold shadow-xs transition-colors cursor-pointer"
            >
              <span>Launch Dashboard</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="pt-14 pb-16 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full">
        <div className="max-w-3xl space-y-5">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#E6F4F5] border border-[#B8E0E3] text-[#167D83] text-xs font-medium">
            <span className="w-2 h-2 rounded-full bg-[#167D83]"></span>
            <span>Pune Heterogeneous Traffic Count Dataset Calibrated</span>
          </div>

          <h1 className="text-3xl sm:text-4xl lg:text-5xl font-extrabold tracking-tight text-slate-900 leading-[1.15]">
            Empirical Urban Traffic Pattern Intelligence & Predictive Forecasting
          </h1>

          <p className="text-base sm:text-lg text-slate-600 leading-relaxed max-w-2xl">
            A specialized transportation analytics system engineered for municipal planning, corridor bottleneck diagnosis, and multi-horizon vehicular flow forecasting.
          </p>

          <div className="pt-2 flex flex-wrap items-center gap-3">
            <Link
              to="/overview"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-md bg-[#167D83] hover:bg-[#126469] text-white text-sm font-semibold shadow-xs transition-all cursor-pointer"
            >
              <TrendingUp className="w-4 h-4" />
              <span>Open Operations Console</span>
            </Link>
            <Link
              to="/traffic-map"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-md bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 text-sm font-medium transition-colors cursor-pointer"
            >
              <MapPin className="w-4 h-4 text-slate-500" />
              <span>Explore Spatial Corridors</span>
            </Link>
          </div>
        </div>

        {/* Real Metrics Banner */}
        <div className="mt-12 grid grid-cols-2 lg:grid-cols-4 gap-4 p-5 rounded-lg bg-white border border-slate-200 shadow-xs">
          <div className="p-3 border-r border-slate-100 last:border-none">
            <span className="text-2xl font-bold tabular-nums text-slate-900">3 Chowks</span>
            <p className="text-xs text-slate-500 mt-0.5">Alankar, Jehangir & RTO Junctions</p>
          </div>
          <div className="p-3 border-r border-slate-100 last:border-none">
            <span className="text-2xl font-bold tabular-nums text-[#167D83]">4 Ensembles</span>
            <p className="text-xs text-slate-500 mt-0.5">LightGBM, XGBoost, Random Forest, Ridge</p>
          </div>
          <div className="p-3 border-r border-slate-100 last:border-none">
            <span className="text-2xl font-bold tabular-nums text-slate-900">4 Horizons</span>
            <p className="text-xs text-slate-500 mt-0.5">15-min, 30-min, 1-hour & 24-hour predictions</p>
          </div>
          <div className="p-3">
            <span className="text-2xl font-bold text-emerald-700">100% Local</span>
            <p className="text-xs text-slate-500 mt-0.5">Zero cloud data transmission / privacy safe</p>
          </div>
        </div>
      </section>

      {/* Core Capabilities Grid */}
      <section id="capabilities" className="py-14 bg-white border-y border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-10">
          <div className="max-w-2xl space-y-2">
            <span className="text-xs font-bold uppercase tracking-wider text-[#167D83]">
              System Capabilities
            </span>
            <h2 className="text-2xl sm:text-3xl font-bold text-slate-900 tracking-tight">
              Designed for Traffic Authorities & Transportation Engineers
            </h2>
            <p className="text-sm text-slate-600">
              Transform high-volume raw video count observations into actionable operational intelligence.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {/* Card 1 */}
            <div className="p-6 rounded-lg bg-slate-50/70 border border-slate-200/90 space-y-3 hover:border-slate-300 transition-colors">
              <div className="w-10 h-10 rounded-md bg-[#E6F4F5] text-[#167D83] flex items-center justify-center">
                <TrendingUp className="w-5 h-5" />
              </div>
              <h3 className="text-base font-semibold text-slate-900">Multi-Horizon Forecasting</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Trained recursive machine learning models project incoming vehicular volume at 15m, 30m, 1h, and 24h intervals with calibrated confidence intervals.
              </p>
              <Link to="/forecasting" className="inline-flex items-center gap-1 text-xs font-semibold text-[#167D83] hover:underline pt-2">
                <span>View Forecast Engine</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            {/* Card 2 */}
            <div className="p-6 rounded-lg bg-slate-50/70 border border-slate-200/90 space-y-3 hover:border-slate-300 transition-colors">
              <div className="w-10 h-10 rounded-md bg-blue-slate-light text-[#4B83A6] flex items-center justify-center">
                <MapPin className="w-5 h-5" />
              </div>
              <h3 className="text-base font-semibold text-slate-900">Corridor GIS Telemetry</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Geospatial visualization of monitored intersections across Pune's road network with camera coverage markers and real-time density overlays.
              </p>
              <Link to="/traffic-map" className="inline-flex items-center gap-1 text-xs font-semibold text-[#167D83] hover:underline pt-2">
                <span>Inspect Spatial Map</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            {/* Card 3 */}
            <div className="p-6 rounded-lg bg-slate-50/70 border border-slate-200/90 space-y-3 hover:border-slate-300 transition-colors">
              <div className="w-10 h-10 rounded-md bg-amber-50 text-amber-700 flex items-center justify-center">
                <AlertTriangle className="w-5 h-5" />
              </div>
              <h3 className="text-base font-semibold text-slate-900">Congestion Intelligence</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Empirical percentile thresholding (P50, P75, P90) triggers proactive congestion alerts before physical queues propagate to upstream junctions.
              </p>
              <Link to="/congestion-alerts" className="inline-flex items-center gap-1 text-xs font-semibold text-[#167D83] hover:underline pt-2">
                <span>Review Alerts Console</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            {/* Card 4 */}
            <div className="p-6 rounded-lg bg-slate-50/70 border border-slate-200/90 space-y-3 hover:border-slate-300 transition-colors">
              <div className="w-10 h-10 rounded-md bg-indigo-50 text-indigo-700 flex items-center justify-center">
                <Layers className="w-5 h-5" />
              </div>
              <h3 className="text-base font-semibold text-slate-900">Modal Fleet Composition</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Granular categorization across Indian urban traffic segments: Two-Wheelers, Autos, Cars, Buses, and Trucks for lane policy evaluation.
              </p>
              <Link to="/historical-patterns" className="inline-flex items-center gap-1 text-xs font-semibold text-[#167D83] hover:underline pt-2">
                <span>Analyze Fleet Patterns</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            {/* Card 5 */}
            <div className="p-6 rounded-lg bg-slate-50/70 border border-slate-200/90 space-y-3 hover:border-slate-300 transition-colors">
              <div className="w-10 h-10 rounded-md bg-emerald-50 text-emerald-700 flex items-center justify-center">
                <Cpu className="w-5 h-5" />
              </div>
              <h3 className="text-base font-semibold text-slate-900">Residual & Error Diagnostics</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Complete holdout evaluation with MAE, RMSE, and WAPE metrics, error decay across prediction horizons, and reliability score transparency.
              </p>
              <Link to="/model-analysis" className="inline-flex items-center gap-1 text-xs font-semibold text-[#167D83] hover:underline pt-2">
                <span>Inspect Model Benchmarks</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            {/* Card 6 */}
            <div className="p-6 rounded-lg bg-slate-50/70 border border-slate-200/90 space-y-3 hover:border-slate-300 transition-colors">
              <div className="w-10 h-10 rounded-md bg-slate-100 text-slate-700 flex items-center justify-center">
                <Database className="w-5 h-5" />
              </div>
              <h3 className="text-base font-semibold text-slate-900">Dataset Ingestion Engine</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Automated schema validation, Zip-Slip archive defense, data quality profiling, missing interval interpolation, and feature extraction.
              </p>
              <Link to="/dataset-management" className="inline-flex items-center gap-1 text-xs font-semibold text-[#167D83] hover:underline pt-2">
                <span>Manage Datasets</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Target Corridors Section */}
      <section id="corridors" className="py-14 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 w-full space-y-8">
        <div className="max-w-2xl space-y-2">
          <span className="text-xs font-bold uppercase tracking-wider text-[#167D83]">
            Target Deployment Study
          </span>
          <h2 className="text-2xl sm:text-3xl font-bold text-slate-900 tracking-tight">
            Pune Urban Arterial Testbed
          </h2>
          <p className="text-sm text-slate-600">
            Validated against authentic ground-truth observations collected during January 2023.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="p-5 rounded-lg bg-white border border-slate-200 space-y-2.5 shadow-xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-bold text-[#167D83]">NODE 01</span>
              <span className="text-[11px] font-mono text-slate-500">18.5283° N, 73.8744° E</span>
            </div>
            <h4 className="text-base font-semibold text-slate-900">Alankar Chowk</h4>
            <p className="text-xs text-slate-600 leading-relaxed">
              Major commercial junction linking inner core arterials. High auto and two-wheeler modal split during morning peak hours (09:00 - 11:30).
            </p>
          </div>

          <div className="p-5 rounded-lg bg-white border border-slate-200 space-y-2.5 shadow-xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-bold text-[#167D83]">NODE 02</span>
              <span className="text-[11px] font-mono text-slate-500">18.5312° N, 73.8731° E</span>
            </div>
            <h4 className="text-base font-semibold text-slate-900">Jehangir Chowk</h4>
            <p className="text-xs text-slate-600 leading-relaxed">
              Hospital and institutional corridor with critical ambulance priority routes. Pronounced evening congestion between 17:30 and 20:30.
            </p>
          </div>

          <div className="p-5 rounded-lg bg-white border border-slate-200 space-y-2.5 shadow-xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-bold text-[#167D83]">NODE 03</span>
              <span className="text-[11px] font-mono text-slate-500">18.5334° N, 73.8690° E</span>
            </div>
            <h4 className="text-base font-semibold text-slate-900">RTO Chowk</h4>
            <p className="text-xs text-slate-600 leading-relaxed">
              Multi-leg transit convergence nexus with high heavy-vehicle and bus volumes connecting to regional transit terminals.
            </p>
          </div>
        </div>
      </section>

      {/* Primary CTA Section */}
      <section className="py-14 bg-[#172B3A] text-white">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 text-center space-y-5">
          <h2 className="text-2xl sm:text-3xl font-bold tracking-tight">
            Ready to Explore the Operational Analytics Console?
          </h2>
          <p className="text-sm text-slate-300 max-w-xl mx-auto leading-relaxed">
            Access real-time telemetry comparisons, trigger multi-horizon forecasts, and configure corridor congestion thresholds.
          </p>
          <div className="pt-2 flex justify-center">
            <Link
              to="/overview"
              className="inline-flex items-center gap-2 px-6 py-3 rounded-md bg-[#167D83] hover:bg-[#126469] text-white font-semibold text-sm shadow-sm transition-all cursor-pointer"
            >
              <span>Launch Operations Dashboard</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </section>

      {/* Public Footer */}
      <footer className="mt-auto bg-white border-t border-slate-200 py-8 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500">
          <div className="flex items-center gap-2">
            <span className="font-semibold text-slate-800">TrafficSense AI</span>
            <span>•</span>
            <span>Intelligent Traffic Pattern Analysis & Forecasting</span>
          </div>

          <div className="flex items-center gap-4 text-xs">
            <Link to="/privacy-policy" className="hover:text-slate-800 transition-colors">
              Privacy Policy
            </Link>
            <span>•</span>
            <Link to="/terms-and-conditions" className="hover:text-slate-800 transition-colors">
              Terms of Use
            </Link>
            <span>•</span>
            <Link to="/overview" className="text-[#167D83] font-semibold hover:underline">
              Operations Dashboard
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
};
