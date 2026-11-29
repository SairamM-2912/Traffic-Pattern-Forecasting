import React from 'react';
import { Link } from 'react-router-dom';
import { Shield, FileText, ArrowLeft, Database, Lock, Eye, Server, RefreshCw, Mail, AlertCircle } from 'lucide-react';
import { SEO } from '../components/common/SEO';

export const PrivacyPolicyPage: React.FC = () => {
  return (
    <div className="space-y-8 max-w-4xl mx-auto py-4 text-slate-800">
      <SEO
        title="Privacy Policy"
        description="TrafficSense AI Privacy Policy details how vehicular dataset uploads, system telemetry, and local forecasting models handle data with strict privacy safeguards."
        canonical={`${window.location.origin}/privacy-policy`}
      />

      {/* Navigation Breadcrumb */}
      <div className="flex items-center gap-2 text-xs font-mono text-slate-500">
        <Link to="/" className="hover:text-[#167D83] flex items-center gap-1 transition-colors">
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>System Overview</span>
        </Link>
        <span>/</span>
        <span className="text-[#167D83] font-semibold">Privacy Policy</span>
      </div>

      {/* Header Banner */}
      <div className="p-6 sm:p-8 rounded-2xl bg-white border border-slate-200/90 shadow-card space-y-4">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-xl bg-[#E6F4F5] border border-[#B8E0E3] text-[#167D83] flex items-center justify-center shadow-xs">
            <Shield className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-slate-900">
              Privacy Policy
            </h1>
            <p className="text-xs sm:text-sm text-slate-500 mt-1">
              Effective Date: November 29, 2026 • Version 1.0 (Phase 6 Final Integration)
            </p>
          </div>
        </div>

        <p className="text-sm text-slate-600 leading-relaxed max-w-2xl">
          TrafficSense AI ("the Platform", "we", "our") is an intelligent traffic pattern analysis and machine learning forecasting system designed for urban vehicular flow research. This Privacy Policy discloses our authentic data practices, collection scopes, local storage mechanisms, and user privacy safeguards.
        </p>

        {/* Notice Box */}
        <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 flex items-start gap-2.5">
          <AlertCircle className="w-4 h-4 text-[#167D83] shrink-0 mt-0.5" />
          <span>
            <strong>Transparency Notice:</strong> TrafficSense AI processes observational vehicular count records (e.g. Pune heterogeneous traffic count dataset). We do not collect individual driver identities, license plates, biometric tracking data, or personal consumer accounts.
          </span>
        </div>
      </div>

      {/* Content Sections */}
      <div className="space-y-6 text-sm leading-relaxed text-slate-700">
        
        {/* Section 1 */}
        <section className="p-6 rounded-2xl bg-white border border-slate-200/90 shadow-xs space-y-3">
          <div className="flex items-center gap-2 text-[#167D83] font-semibold text-base">
            <Database className="w-4 h-4" />
            <h2>1. Information Collected by the Application</h2>
          </div>
          <p>
            When utilizing TrafficSense AI, data collection is strictly confined to telemetry and urban transportation research files:
          </p>
          <ul className="list-disc list-inside space-y-1.5 pl-2 text-slate-600">
            <li>
              <strong>Vehicular Count Records:</strong> Timestamps, intersection/junction identifiers (e.g., Alankar Chowk, Jehangir Chowk, RTO Chowk), camera numbers, directional codes, and categorical volume counts across Two-Wheelers, Autos, Cars, Buses, and Trucks.
            </li>
            <li>
              <strong>Uploaded Files & Metadata:</strong> File names, file sizes, MIME types, and column schema profiles of uploaded CSV or ZIP archives.
            </li>
            <li>
              <strong>Local Computation Telemetry:</strong> Inference latencies, algorithm model parameters, convergence logs, and forecast evaluation metrics (MAE, RMSE, WAPE).
            </li>
            <li>
              <strong>Server Access Logs:</strong> IP address, browser User-Agent, and HTTP request headers standardly recorded by the Uvicorn/FastAPI web server for operational monitoring and debugging.
            </li>
          </ul>
        </section>

        {/* Section 2 */}
        <section className="p-6 rounded-2xl bg-white border border-slate-200/90 shadow-xs space-y-3">
          <div className="flex items-center gap-2 text-[#167D83] font-semibold text-base">
            <FileText className="w-4 h-4" />
            <h2>2. Dataset Upload and Processing Pipeline</h2>
          </div>
          <p>
            Uploaded datasets are handled with structured ingestion and sandboxed verification:
          </p>
          <ul className="list-disc list-inside space-y-1.5 pl-2 text-slate-600">
            <li>
              <strong>Storage Location:</strong> Raw uploaded files are archived locally under the host system's <code className="text-[#167D83] bg-slate-100 px-1.5 py-0.5 rounded text-xs font-mono font-medium">data/uploads/</code> and <code className="text-[#167D83] bg-slate-100 px-1.5 py-0.5 rounded text-xs font-mono font-medium">data/raw/</code> directories.
            </li>
            <li>
              <strong>Archive Integrity & Safety:</strong> ZIP archives are inspected against path traversal vulnerabilities ("Zip Slip") and validated to ensure uncompressed payload limits do not exceed safe boundaries (250 MB ceiling).
            </li>
            <li>
              <strong>No External Model Training:</strong> All machine learning models (Ridge Regression, Random Forest, XGBoost, LightGBM) run locally on the server or workstation hosting the FastAPI backend. No datasets are sent to commercial third-party LLM providers or advertising networks.
            </li>
          </ul>
        </section>

        {/* Section 3 */}
        <section className="p-6 rounded-2xl bg-white border border-slate-200/90 shadow-xs space-y-3">
          <div className="flex items-center gap-2 text-[#167D83] font-semibold text-base">
            <Lock className="w-4 h-4" />
            <h2>3. Account Information & Authentication</h2>
          </div>
          <p>
            In its current research and evaluation release, TrafficSense AI operates in a standalone, local-first dashboard configuration. The platform does not require, prompt for, or store personal user accounts, passwords, or payment credentials. In future multi-tenant enterprise deployments, authentication credentials will be governed by encrypted token-based sessions.
          </p>
        </section>

        {/* Section 4 */}
        <section className="p-6 rounded-2xl bg-white border border-slate-200/90 shadow-xs space-y-3">
          <div className="flex items-center gap-2 text-[#167D83] font-semibold text-base">
            <Server className="w-4 h-4" />
            <h2>4. Database Storage Practices</h2>
          </div>
          <p>
            Structured metadata and historical inferences are persisted in a relational SQLite or PostgreSQL database (e.g. <code className="text-[#167D83] bg-slate-100 px-1.5 py-0.5 rounded text-xs font-mono font-medium">data/trafficsense.db</code>). The database maintains four structured tables:
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-xs">
              <span className="font-mono text-[#167D83] font-bold">datasets_metadata</span>
              <p className="text-slate-600 mt-1">Tracks file checksums, row counts, cleaning status, and spatial junction coordinates.</p>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-xs">
              <span className="font-mono text-[#167D83] font-bold">ml_models_registry</span>
              <p className="text-slate-600 mt-1">Indexes trained model weights, hyperparameter profiles, and validation accuracy.</p>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-xs">
              <span className="font-mono text-[#167D83] font-bold">forecast_history</span>
              <p className="text-slate-600 mt-1">Stores timestamped horizon predictions and calculated confidence intervals.</p>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-xs">
              <span className="font-mono text-[#167D83] font-bold">smart_alerts_history</span>
              <p className="text-slate-600 mt-1">Logs threshold-exceeded congestion incidents, severities, and junction coordinates.</p>
            </div>
          </div>
        </section>

        {/* Section 5 */}
        <section className="p-6 rounded-2xl bg-white border border-slate-200/90 shadow-xs space-y-3">
          <div className="flex items-center gap-2 text-[#167D83] font-semibold text-base">
            <Eye className="w-4 h-4" />
            <h2>5. Cookies, LocalStorage & Analytics Usage</h2>
          </div>
          <p>
            We use browser <code className="text-[#167D83] bg-slate-100 px-1.5 py-0.5 rounded text-xs font-mono font-medium">localStorage</code> strictly for user experience continuity:
          </p>
          <ul className="list-disc list-inside space-y-1 pl-2 text-slate-600">
            <li>
              <strong>Consent Preferences:</strong> Recorded under key <code className="text-[#167D83] bg-slate-100 px-1.5 py-0.5 rounded text-xs font-mono font-medium">trafficsense_cookie_consent</code> to remember your privacy choices.
            </li>
            <li>
              <strong>UI Dashboard Preferences:</strong> Memorizing active junction filter selections and map zoom levels.
            </li>
            <li>
              <strong>Zero Ad-Tracking Cookies:</strong> We do not deploy third-party advertising cookies, retargeting pixels, or behavioral marketing identifiers.
            </li>
          </ul>
        </section>

        {/* Section 6 */}
        <section className="p-6 rounded-2xl bg-white border border-slate-200/90 shadow-xs space-y-3">
          <div className="flex items-center gap-2 text-[#167D83] font-semibold text-base">
            <RefreshCw className="w-4 h-4" />
            <h2>6. Third-Party Services and CDNs</h2>
          </div>
          <p>
            The web client utilizes limited external content distribution networks to render maps and typography:
          </p>
          <ul className="list-disc list-inside space-y-1 pl-2 text-slate-600">
            <li>
              <strong>OpenStreetMap:</strong> Cartographic map tiles displayed in the Traffic Map module are fetched from OpenStreetMap tile servers (<code className="text-[#167D83] bg-slate-100 px-1.5 py-0.5 rounded text-xs font-mono font-medium">*.tile.openstreetmap.org</code>). Their standard request privacy policy applies to raw tile requests.
            </li>
            <li>
              <strong>Google Fonts:</strong> Web fonts (<code className="text-[#167D83] bg-slate-100 px-1.5 py-0.5 rounded text-xs font-mono font-medium">Inter</code> and <code className="text-[#167D83] bg-slate-100 px-1.5 py-0.5 rounded text-xs font-mono font-medium">JetBrains Mono</code>) are served via Google Fonts CDN.
            </li>
          </ul>
        </section>

        {/* Section 7 */}
        <section className="p-6 rounded-2xl bg-white border border-slate-200/90 shadow-xs space-y-3">
          <div className="flex items-center gap-2 text-[#167D83] font-semibold text-base">
            <Shield className="w-4 h-4" />
            <h2>7. Data Retention & Deletion Procedures</h2>
          </div>
          <p>
            Users and system operators maintain complete control over data retention:
          </p>
          <ul className="list-disc list-inside space-y-1.5 pl-2 text-slate-600">
            <li>
              <strong>Dataset Purging:</strong> Uploaded datasets and derived cleaning reports may be deleted directly from the host filesystem or via the administrative interface.
            </li>
            <li>
              <strong>Forecast History:</strong> Forecast logs and generated smart alerts persist until manually cleared or truncated via the database maintenance scripts.
            </li>
            <li>
              <strong>Client-Side Wipe:</strong> You can completely clear all client preferences and consent choices at any time by clearing your browser's Local Storage for this origin.
            </li>
          </ul>
        </section>

        {/* Section 8 */}
        <section className="p-6 rounded-2xl bg-white border border-slate-200/90 shadow-xs space-y-3">
          <div className="flex items-center gap-2 text-[#167D83] font-semibold text-base">
            <Mail className="w-4 h-4" />
            <h2>8. Privacy Contact & Owner Confirmation</h2>
          </div>
          <p>
            If you have questions, feedback, or data privacy inquiries regarding the TrafficSense AI platform, please contact the project administrator or maintainers:
          </p>
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-1 text-xs text-slate-700">
            <p><strong>Organization / Institution:</strong> [Organization Name – To be confirmed upon hosting]</p>
            <p><strong>Lead Maintainer / DPO:</strong> [Data Protection Officer / Technical Lead Placeholder]</p>
            <p><strong>Contact Email:</strong> [contact@trafficsense-ai.internal / privacy-placeholder@domain.org]</p>
            <p><strong>Physical Address:</strong> [Institutional / Project Office Address Placeholder]</p>
          </div>
        </section>

      </div>

      {/* Back to Home Button */}
      <div className="pt-4 flex items-center justify-between border-t border-slate-200">
        <Link
          to="/"
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-white hover:bg-slate-50 border border-slate-200 text-xs font-medium text-[#167D83] hover:text-[#126469] transition-colors shadow-xs"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Return to Dashboard</span>
        </Link>
        <Link
          to="/terms-and-conditions"
          className="text-xs text-slate-500 hover:text-slate-800 underline transition-colors"
        >
          View Terms & Conditions
        </Link>
      </div>
    </div>
  );
};
