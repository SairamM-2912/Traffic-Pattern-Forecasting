import React, { useState, useEffect, useCallback } from 'react';
import {
  Clock,
  Calendar,
  Layers,
  Car,
  Grid,
  Calculator,
  RefreshCw,
  AlertCircle,
} from 'lucide-react';
import { PageHeader } from '../components/common/PageHeader';
import { StatusBadge } from '../components/common/StatusBadge';
import { SEO } from '../components/common/SEO';
import { AnalyticsFiltersBar } from '../components/analytics/AnalyticsFiltersBar';
import { AnalyticsKpiCards } from '../components/analytics/AnalyticsKpiCards';
import { HourlyChart } from '../components/analytics/HourlyChart';
import { DailyChart } from '../components/analytics/DailyChart';
import { JunctionComparisonChart } from '../components/analytics/JunctionComparisonChart';
import { VehicleCategoryChart } from '../components/analytics/VehicleCategoryChart';
import { TrafficHeatmapGrid } from '../components/analytics/TrafficHeatmapGrid';
import { StatisticsTable } from '../components/analytics/StatisticsTable';
import { InsightsFeed } from '../components/analytics/InsightsFeed';

import {
  AnalyticsFilters,
  AnalyticsOverview,
  HourlyAnalysis,
  DailyAnalysis,
  JunctionAnalysis,
  VehicleAnalysis,
  HeatmapData,
  StatisticalAnalysis,
  InsightsResponse,
  fetchAnalyticsOverview,
  fetchHourlyAnalysis,
  fetchDailyAnalysis,
  fetchJunctionAnalysis,
  fetchVehicleAnalysis,
  fetchHeatmapData,
  fetchStatisticalAnalysis,
  fetchInsights,
} from '../api/analytics';

type ActiveTab = 'hourly' | 'daily' | 'junctions' | 'vehicles' | 'heatmap' | 'statistics';

export const HistoricalPatternsPage: React.FC = () => {
  const [filters, setFilters] = useState<AnalyticsFilters>({
    dataset_id: 'pune-traffic',
  });

  const [activeTab, setActiveTab] = useState<ActiveTab>('hourly');
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // Analytical data states
  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);
  const [hourlyData, setHourlyData] = useState<HourlyAnalysis | null>(null);
  const [dailyData, setDailyData] = useState<DailyAnalysis | null>(null);
  const [junctionData, setJunctionData] = useState<JunctionAnalysis | null>(null);
  const [vehicleData, setVehicleData] = useState<VehicleAnalysis | null>(null);
  const [heatmapData, setHeatmapData] = useState<HeatmapData | null>(null);
  const [statisticalData, setStatisticalData] = useState<StatisticalAnalysis | null>(null);
  const [insightsData, setInsightsData] = useState<InsightsResponse | null>(null);

  const loadAnalytics = useCallback(async () => {
    setIsLoading(true);
    setErrorMessage(null);

    try {
      // Parallel fetch of all EDA views
      const [
        overviewRes,
        hourlyRes,
        dailyRes,
        junctionRes,
        vehicleRes,
        heatmapRes,
        statsRes,
        insightsRes,
      ] = await Promise.all([
        fetchAnalyticsOverview(filters),
        fetchHourlyAnalysis(filters),
        fetchDailyAnalysis(filters),
        fetchJunctionAnalysis(filters),
        fetchVehicleAnalysis(filters),
        fetchHeatmapData(filters),
        fetchStatisticalAnalysis(filters),
        fetchInsights(filters),
      ]);

      setOverview(overviewRes);
      setHourlyData(hourlyRes);
      setDailyData(dailyRes);
      setJunctionData(junctionRes);
      setVehicleData(vehicleRes);
      setHeatmapData(heatmapRes);
      setStatisticalData(statsRes);
      setInsightsData(insightsRes);
    } catch (err: any) {
      console.error('Failed to load EDA analytics:', err);
      setErrorMessage(
        err.message || 'Failed to load exploratory data analysis from backend services.'
      );
    } finally {
      setIsLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  const tabs: Array<{ id: ActiveTab; label: string; icon: React.ElementType }> = [
    { id: 'hourly', label: 'Hourly Diurnal Flow', icon: Clock },
    { id: 'daily', label: 'Daily Trends', icon: Calendar },
    { id: 'junctions', label: 'Junction Comparison', icon: Layers },
    { id: 'vehicles', label: 'Vehicle Fleet Split', icon: Car },
    { id: 'heatmap', label: 'Traffic Heatmap', icon: Grid },
    { id: 'statistics', label: 'Descriptive Statistics', icon: Calculator },
  ];

  return (
    <div className="space-y-6">
      <SEO
        title="Historical Patterns & EDA"
        description="Exploratory data analysis of Pune traffic counts: diurnal flow curves, modal fleet composition, peak-hour clustering, and statistical summaries."
      />
      <PageHeader
        title="Exploratory Data Analysis & Historical Patterns"
        subtitle="Empirical diurnal curves, modal fleet composition, junction telemetry comparison, and non-parametric statistical metrics."
        badge={
          <StatusBadge
            status={isLoading ? 'loading' : overview ? 'ready' : 'idle'}
            label={
              isLoading
                ? 'Computing Metrics...'
                : overview
                ? `${overview.total_records.toLocaleString()} Snapshots Analyzed`
                : 'EDA Engine Ready'
            }
          />
        }
      />

      {/* Error Banner if any */}
      {errorMessage && (
        <div className="bg-rose-50 border border-rose-200 rounded-xl p-4 flex items-center justify-between text-xs font-mono text-rose-800 shadow-xs">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
            <span>{errorMessage}</span>
          </div>
          <button
            onClick={loadAnalytics}
            className="flex items-center gap-1.5 px-3 py-1 bg-rose-600 hover:bg-rose-700 rounded text-white font-medium transition-colors shadow-xs"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Retry</span>
          </button>
        </div>
      )}

      {/* Filter Control Toolbar */}
      <AnalyticsFiltersBar
        filters={filters}
        onChange={setFilters}
        availableJunctions={overview?.available_junctions || []}
        availableCameras={overview?.available_cameras || []}
        availableDirections={overview?.available_directions || []}
        vehicleCategories={overview?.vehicle_categories || []}
        availableDates={overview?.available_dates || []}
        isLoading={isLoading}
        onRefresh={loadAnalytics}
      />

      {/* Analytical KPI Cards */}
      <AnalyticsKpiCards overview={overview} isLoading={isLoading} />

      {/* Automated Pattern Insights Engine */}
      <InsightsFeed data={insightsData} isLoading={isLoading} />

      {/* Tab Navigation for Detailed Analytical Views */}
      <div className="space-y-4">
        <div className="flex items-center gap-2 overflow-x-auto border-b border-slate-200 pb-2">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-3.5 py-2 rounded-lg text-xs font-medium transition-colors whitespace-nowrap ${
                  isActive
                    ? 'bg-[#167D83] text-white shadow-xs'
                    : 'bg-white text-slate-600 hover:text-slate-900 border border-slate-200 hover:bg-slate-50'
                }`}
              >
                <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-white' : 'text-slate-500'}`} />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>

        {/* Tab View Panels */}
        <div>
          {activeTab === 'hourly' && (
            <HourlyChart data={hourlyData} isLoading={isLoading} />
          )}

          {activeTab === 'daily' && (
            <DailyChart data={dailyData} isLoading={isLoading} />
          )}

          {activeTab === 'junctions' && (
            <JunctionComparisonChart data={junctionData} isLoading={isLoading} />
          )}

          {activeTab === 'vehicles' && (
            <VehicleCategoryChart data={vehicleData} isLoading={isLoading} />
          )}

          {activeTab === 'heatmap' && (
            <TrafficHeatmapGrid data={heatmapData} isLoading={isLoading} />
          )}

          {activeTab === 'statistics' && (
            <StatisticsTable data={statisticalData} isLoading={isLoading} />
          )}
        </div>
      </div>
    </div>
  );
};
