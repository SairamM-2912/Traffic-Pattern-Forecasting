import React, { useState, useEffect, useCallback } from 'react';
import {
  ShieldAlert,
  ShieldCheck,
  AlertTriangle,
  Info,
  RefreshCw,
  Sliders,
  Check,
  CheckCheck,
} from 'lucide-react';
import { PageHeader } from '../components/common/PageHeader';
import { Card } from '../components/common/Card';
import { StatusBadge } from '../components/common/StatusBadge';
import { EmptyState } from '../components/common/EmptyState';
import { SEO } from '../components/common/SEO';
import {
  fetchAlerts,
  generateAlerts,
  acknowledgeAlert,
  resolveAlert,
  fetchThresholds,
  recalculateThresholds,
  SmartAlert,
  AlertsResponse,
  CongestionThreshold,
} from '../api/phase5';

export const CongestionAlertsPage: React.FC = () => {
  const [alertsData, setAlertsData] = useState<AlertsResponse | null>(null);
  const [thresholds, setThresholds] = useState<CongestionThreshold[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isGenerating, setIsGenerating] = useState<boolean>(false);
  const [isRecalculating, setIsRecalculating] = useState<boolean>(false);
  const [actionInProgress, setActionInProgress] = useState<string | null>(null);

  // Filters
  const [severityFilter, setSeverityFilter] = useState<'ALL' | 'CRITICAL' | 'WARNING' | 'INFO'>('ALL');
  const [statusFilter, setStatusFilter] = useState<'all' | 'active' | 'acknowledged' | 'resolved'>('all');
  const [junctionFilter, setJunctionFilter] = useState<string>('ALL');

  const loadData = useCallback(async () => {
    setIsLoading(true);
    try {
      const [alertsRes, threshRes] = await Promise.all([
        fetchAlerts({
          severity: severityFilter === 'ALL' ? undefined : severityFilter,
          status: statusFilter === 'all' ? undefined : statusFilter,
          junction: junctionFilter === 'ALL' ? undefined : junctionFilter,
        }),
        fetchThresholds(),
      ]);
      setAlertsData(alertsRes);
      setThresholds(threshRes.thresholds);
    } catch (err) {
      console.error('Failed to load alert intelligence:', err);
    } finally {
      setIsLoading(false);
    }
  }, [severityFilter, statusFilter, junctionFilter]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleGenerateAlerts = async () => {
    setIsGenerating(true);
    try {
      await generateAlerts();
      await loadData();
    } catch (err) {
      console.error('Failed to evaluate alerts:', err);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleRecalculateThresholds = async () => {
    setIsRecalculating(true);
    try {
      await recalculateThresholds();
      await loadData();
    } catch (err) {
      console.error('Failed to recalculate thresholds:', err);
    } finally {
      setIsRecalculating(false);
    }
  };

  const handleAcknowledge = async (alertId: string) => {
    setActionInProgress(alertId);
    try {
      await acknowledgeAlert(alertId);
      await loadData();
    } catch (err) {
      console.error('Failed to acknowledge alert:', err);
    } finally {
      setActionInProgress(null);
    }
  };

  const handleResolve = async (alertId: string) => {
    setActionInProgress(alertId);
    try {
      await resolveAlert(alertId);
      await loadData();
    } catch (err) {
      console.error('Failed to resolve alert:', err);
    } finally {
      setActionInProgress(null);
    }
  };

  const getSeverityBadge = (severity: 'INFO' | 'WARNING' | 'CRITICAL') => {
    switch (severity) {
      case 'CRITICAL':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-rose-50 text-rose-700 border border-rose-200">
            <ShieldAlert className="w-3 h-3 text-rose-600" />
            CRITICAL
          </span>
        );
      case 'WARNING':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-amber-50 text-amber-700 border border-amber-200">
            <AlertTriangle className="w-3 h-3 text-amber-600" />
            WARNING
          </span>
        );
      case 'INFO':
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-[#E6F4F5] text-[#126469] border border-[#B8E0E3]">
            <Info className="w-3 h-3 text-[#167D83]" />
            INFO
          </span>
        );
    }
  };

  const getStatusBadge = (status: 'active' | 'acknowledged' | 'resolved') => {
    switch (status) {
      case 'active':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-rose-50 text-rose-700 border border-rose-200">
            <span className="w-1.5 h-1.5 rounded-full bg-rose-500 animate-pulse" />
            ACTIVE
          </span>
        );
      case 'acknowledged':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-amber-50 text-amber-700 border border-amber-200">
            <Check className="w-3 h-3 text-amber-600" />
            ACKNOWLEDGED
          </span>
        );
      case 'resolved':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
            <CheckCheck className="w-3 h-3 text-emerald-600" />
            RESOLVED
          </span>
        );
    }
  };

  const activeCount = alertsData?.active_count ?? 0;
  const acknowledgedCount = alertsData?.acknowledged_count ?? 0;
  const resolvedCount = alertsData?.resolved_count ?? 0;
  const totalCount = alertsData?.total_alerts ?? 0;

  return (
    <div className="space-y-6">
      <SEO
        title="Smart Congestion Alerts"
        description="Rule-based anomaly detection, percentile-calibrated congestion boundaries, and proactive dispatch notifications for Pune traffic junctions."
      />
      <PageHeader
        title="Smart Congestion Alerts & Threshold Intelligence"
        subtitle="Rule-based anomaly detection, percentile-calibrated congestion boundaries, and proactive dispatch notifications."
        badge={
          <StatusBadge
            status={activeCount > 0 ? 'warning' : 'operational'}
            label={activeCount > 0 ? `${activeCount} Active Alerts` : 'Corridors Nominal'}
          />
        }
        actions={
          <div className="flex items-center gap-2">
            <button
              onClick={handleRecalculateThresholds}
              disabled={isRecalculating}
              className="px-3 py-1.5 rounded-lg text-xs font-medium bg-white text-slate-700 border border-slate-200 hover:bg-slate-50 transition-colors flex items-center gap-1.5 shadow-xs disabled:opacity-50"
              title="Recalculate historical percentiles P50, P75, P90 across all corridors"
            >
              <Sliders className={`w-3.5 h-3.5 text-slate-500 ${isRecalculating ? 'animate-spin' : ''}`} />
              <span>{isRecalculating ? 'Calibrating...' : 'Recalibrate Thresholds'}</span>
            </button>
            <button
              onClick={handleGenerateAlerts}
              disabled={isGenerating}
              className="px-3.5 py-1.5 rounded-lg text-xs font-medium bg-[#167D83] text-white hover:bg-[#126469] transition-colors flex items-center gap-1.5 shadow-xs disabled:opacity-50"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${isGenerating ? 'animate-spin' : ''}`} />
              <span>{isGenerating ? 'Evaluating Rules...' : 'Run Rule Evaluation'}</span>
            </button>
          </div>
        }
      />

      {/* KPI Stats Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl bg-white border border-slate-200/90 shadow-xs relative overflow-hidden">
          <div className="text-[11px] text-slate-500 uppercase tracking-wider font-medium">Active Alerts</div>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="text-2xl font-bold text-rose-600 tabular-nums">{activeCount}</span>
            {activeCount > 0 && <span className="text-[10px] font-medium text-rose-600 bg-rose-50 px-1.5 py-0.5 rounded border border-rose-200">Action Required</span>}
          </div>
          <div className="text-[10px] text-slate-500 mt-1">Requires corridor review</div>
        </div>

        <div className="p-4 rounded-xl bg-white border border-slate-200/90 shadow-xs relative overflow-hidden">
          <div className="text-[11px] text-slate-500 uppercase tracking-wider font-medium">Acknowledged</div>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="text-2xl font-bold text-amber-600 tabular-nums">{acknowledgedCount}</span>
            <span className="text-[10px] font-medium text-amber-700 bg-amber-50 px-1.5 py-0.5 rounded border border-amber-200">In Progress</span>
          </div>
          <div className="text-[10px] text-slate-500 mt-1">Operator reviewed</div>
        </div>

        <div className="p-4 rounded-xl bg-white border border-slate-200/90 shadow-xs relative overflow-hidden">
          <div className="text-[11px] text-slate-500 uppercase tracking-wider font-medium">Resolved</div>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="text-2xl font-bold text-emerald-600 tabular-nums">{resolvedCount}</span>
            <span className="text-[10px] font-medium text-emerald-700 bg-emerald-50 px-1.5 py-0.5 rounded border border-emerald-200">Addressed</span>
          </div>
          <div className="text-[10px] text-slate-500 mt-1">Closed incidents</div>
        </div>

        <div className="p-4 rounded-xl bg-white border border-slate-200/90 shadow-xs relative overflow-hidden">
          <div className="text-[11px] text-slate-500 uppercase tracking-wider font-medium">Total Evaluated</div>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="text-2xl font-bold text-slate-900 tabular-nums">{totalCount}</span>
            <span className="text-[10px] font-medium text-[#167D83] bg-[#E6F4F5] px-1.5 py-0.5 rounded border border-[#B8E0E3]">P50/P75/P90</span>
          </div>
          <div className="text-[10px] text-slate-500 mt-1">Empirical threshold events</div>
        </div>
      </div>

      {/* Filter and Control Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 p-3 rounded-xl bg-white border border-slate-200/90 shadow-xs">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs text-slate-500 font-medium">Severity:</span>
          {(['ALL', 'CRITICAL', 'WARNING', 'INFO'] as const).map((sev) => (
            <button
              key={sev}
              onClick={() => setSeverityFilter(sev)}
              className={`px-2.5 py-1 text-xs rounded-md transition-colors ${
                severityFilter === sev
                  ? 'bg-[#167D83] text-white font-semibold shadow-xs'
                  : 'bg-slate-50 text-slate-600 hover:text-slate-900 border border-slate-200 hover:bg-slate-100 font-medium'
              }`}
            >
              {sev}
            </button>
          ))}

          <span className="text-xs text-slate-500 font-medium ml-2">Status:</span>
          {(['all', 'active', 'acknowledged', 'resolved'] as const).map((st) => (
            <button
              key={st}
              onClick={() => setStatusFilter(st)}
              className={`px-2.5 py-1 text-xs rounded-md capitalize transition-colors ${
                statusFilter === st
                  ? 'bg-[#167D83] text-white font-semibold shadow-xs'
                  : 'bg-slate-50 text-slate-600 hover:text-slate-900 border border-slate-200 hover:bg-slate-100 font-medium'
              }`}
            >
              {st}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-500 font-medium">Junction:</span>
          <select
            value={junctionFilter}
            onChange={(e) => setJunctionFilter(e.target.value)}
            className="px-2.5 py-1 text-xs rounded-md bg-slate-50 text-slate-800 border border-slate-200 focus:outline-none focus:border-[#167D83] focus:ring-1 focus:ring-[#167D83] font-medium"
          >
            <option value="ALL">All Junctions</option>
            <option value="Alankar Chowk">Alankar Chowk</option>
            <option value="Jehangir Chowk">Jehangir Chowk</option>
            <option value="RTO Chowk">RTO Chowk</option>
          </select>
        </div>
      </div>

      {/* Alerts Stream */}
      <Card
        title="Active Incident & Forecasting Warning Stream"
        subtitle="Rule engine outputs matching empirical P90 triggers, surge gradients, and horizon forecasts"
      >
        {isLoading ? (
          <div className="py-12 flex flex-col items-center justify-center gap-2 text-slate-500">
            <RefreshCw className="w-5 h-5 animate-spin text-[#167D83]" />
            <span className="text-xs font-mono">Evaluating active corridor telemetry...</span>
          </div>
        ) : alertsData && alertsData.alerts.length > 0 ? (
          <div className="space-y-3 mt-2">
            {alertsData.alerts.map((alert: SmartAlert) => {
              const isActioning = actionInProgress === alert.alert_id;
              return (
                <div
                  key={alert.alert_id}
                  className={`p-4 rounded-xl border transition-all shadow-xs ${
                    alert.severity === 'CRITICAL'
                      ? 'bg-rose-50/40 border-rose-200 hover:border-rose-300'
                      : alert.severity === 'WARNING'
                      ? 'bg-amber-50/40 border-amber-200 hover:border-amber-300'
                      : 'bg-[#E6F4F5]/30 border-[#B8E0E3] hover:border-[#167D83]/40'
                  }`}
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        {getSeverityBadge(alert.severity)}
                        <span className="text-xs font-mono font-bold text-slate-900">
                          {alert.category}
                        </span>
                        {getStatusBadge(alert.status)}
                        <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-slate-100 text-slate-700 border border-slate-200">
                          {alert.junction} ({alert.direction})
                        </span>
                      </div>
                      <p className="text-xs font-mono text-slate-700 mt-1 max-w-3xl leading-relaxed">
                        {alert.reason}
                      </p>
                    </div>

                    {/* Action buttons */}
                    <div className="flex items-center gap-2 shrink-0">
                      {alert.status === 'active' && (
                        <button
                          onClick={() => handleAcknowledge(alert.alert_id)}
                          disabled={isActioning}
                          className="px-2.5 py-1 text-xs font-mono rounded-md bg-amber-50 hover:bg-amber-100 text-amber-800 border border-amber-200 transition-colors flex items-center gap-1 shadow-xs disabled:opacity-50"
                        >
                          <Check className="w-3 h-3 text-amber-600" />
                          <span>Acknowledge</span>
                        </button>
                      )}
                      {alert.status !== 'resolved' && (
                        <button
                          onClick={() => handleResolve(alert.alert_id)}
                          disabled={isActioning}
                          className="px-2.5 py-1 text-xs font-mono rounded-md bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-200 transition-colors flex items-center gap-1 shadow-xs disabled:opacity-50"
                        >
                          <CheckCheck className="w-3 h-3 text-emerald-600" />
                          <span>Resolve</span>
                        </button>
                      )}
                      {alert.status === 'resolved' && (
                        <span className="text-[10px] font-mono text-slate-500 italic">
                          Resolved {alert.resolved_at ? new Date(alert.resolved_at).toLocaleTimeString() : ''}
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Telemetry Evidence and Context Footer */}
                  <div className="mt-3 pt-2 border-t border-slate-200/80 flex flex-wrap items-center justify-between text-[11px] font-mono text-slate-600 gap-3">
                    <div className="flex flex-wrap items-center gap-4">
                      <span>
                        Detected: <span className="text-slate-900 font-medium">{new Date(alert.detected_at).toLocaleString()}</span>
                      </span>
                      {alert.expected_start && (
                        <span>
                          Expected Onset: <span className="text-[#167D83] font-medium">{new Date(alert.expected_start).toLocaleTimeString()}</span>
                        </span>
                      )}
                      {alert.expected_duration_minutes && (
                        <span>
                          Duration: <span className="text-slate-800 font-medium">{alert.expected_duration_minutes} min</span>
                        </span>
                      )}
                    </div>

                    <div className="flex items-center gap-4">
                      <span>
                        Support Volume: <span className="text-rose-600 font-bold">{alert.supporting_volume} veh</span>
                      </span>
                      <span>
                        Threshold: <span className="text-amber-700 font-bold">{alert.threshold_value} veh</span>
                      </span>
                      <span className="text-slate-500">
                        Engine: {alert.model_used}
                      </span>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="py-8">
            <EmptyState
              icon={ShieldCheck}
              title="No Matching Congestion Alerts"
              description="Corridors are currently within historical baseline percentiles. Run rule evaluation or loosen filter criteria to inspect historical events."
              statusBadge={<StatusBadge status="operational" label="Nominal Flow" size="sm" />}
              specs={[
                { label: 'Filter', value: `${severityFilter} / ${statusFilter}` },
                { label: 'Junction', value: junctionFilter },
                { label: 'Evaluation Daemon', value: 'Active' },
              ]}
            />
          </div>
        )}
      </Card>

      {/* Threshold Calibration Matrix & Rule Definitions */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Empirical Percentiles Card */}
        <Card
          className="lg:col-span-2"
          title="Empirical Congestion Thresholds (Percentile Calibrated)"
          subtitle="Dynamic cutoffs determined from observed historical distributions (P50 = Low, P75 = Moderate, P90 = Severe)"
        >
          <div className="overflow-x-auto mt-2">
            <table className="w-full text-left text-xs font-mono">
              <thead className="bg-slate-50 text-slate-600 border-b border-slate-200">
                <tr>
                  <th className="py-2.5 px-3">Junction</th>
                  <th className="py-2.5 px-3">Direction</th>
                  <th className="py-2.5 px-3 text-right">P50 (Low Max)</th>
                  <th className="py-2.5 px-3 text-right">P75 (Moderate Max)</th>
                  <th className="py-2.5 px-3 text-right">P90 (Severe Cutoff)</th>
                  <th className="py-2.5 px-3">Methodology</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 text-slate-700 bg-white">
                {thresholds.map((t, idx) => (
                  <tr key={`${t.junction}-${t.direction}-${idx}`} className="hover:bg-slate-50/70 transition-colors">
                    <td className="py-2 px-3 font-semibold text-slate-900">{t.junction}</td>
                    <td className="py-2 px-3 text-slate-600">{t.direction}</td>
                    <td className="py-2 px-3 text-right text-emerald-700 font-medium">{t.low_cutoff} veh</td>
                    <td className="py-2 px-3 text-right text-[#167D83] font-medium">{t.moderate_cutoff} veh</td>
                    <td className="py-2 px-3 text-right text-rose-600 font-bold">{t.high_cutoff} veh</td>
                    <td className="py-2 px-3 text-[10px] text-slate-500">{t.methodology}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>

        {/* Rule Trigger Matrix */}
        <Card
          title="Automated Rule Trigger Engine"
          subtitle="Active heuristic logic evaluated on incoming observations & forecasts"
        >
          <div className="space-y-3 mt-2 text-xs font-mono">
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 shadow-xs">
              <div className="flex items-center justify-between text-slate-900 font-bold">
                <span>Severe Congestion</span>
                <span className="text-[10px] font-semibold text-rose-700 bg-rose-50 px-1.5 py-0.5 rounded border border-rose-200">CRITICAL</span>
              </div>
              <div className="text-[11px] text-slate-600 mt-1 leading-relaxed">
                Volume &gt; P90 threshold for &ge; 2 consecutive intervals
              </div>
            </div>

            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 shadow-xs">
              <div className="flex items-center justify-between text-slate-900 font-bold">
                <span>Upcoming Congestion</span>
                <span className="text-[10px] font-semibold text-amber-700 bg-amber-50 px-1.5 py-0.5 rounded border border-amber-200">WARNING</span>
              </div>
              <div className="text-[11px] text-slate-600 mt-1 leading-relaxed">
                Forecast predicts transition to HIGH or SEVERE within 15–60 min
              </div>
            </div>

            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 shadow-xs">
              <div className="flex items-center justify-between text-slate-900 font-bold">
                <span>Rapid Traffic Increase</span>
                <span className="text-[10px] font-semibold text-amber-700 bg-amber-50 px-1.5 py-0.5 rounded border border-amber-200">WARNING</span>
              </div>
              <div className="text-[11px] text-slate-600 mt-1 leading-relaxed">
                Rate-of-change jump &gt; 35% between consecutive intervals
              </div>
            </div>

            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 shadow-xs">
              <div className="flex items-center justify-between text-slate-900 font-bold">
                <span>Unusual Pattern Divergence</span>
                <span className="text-[10px] font-semibold text-[#126469] bg-[#E6F4F5] px-1.5 py-0.5 rounded border border-[#B8E0E3]">INFO</span>
              </div>
              <div className="text-[11px] text-slate-600 mt-1 leading-relaxed">
                Observation diverges &gt; 2 standard deviations from hourly profile
              </div>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
};
