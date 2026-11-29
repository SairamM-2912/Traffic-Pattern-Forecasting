"""
Unit & Integration Tests for Phase 3 Exploratory Data Analysis (EDA)
Tests analytics calculations, filters, mathematical integrity, and API endpoints.
"""
import json
import pytest

from app.services.analytics_service import analytics_service
from app.schemas.analytics import AnalyticsFilterParams


def test_analytics_overview():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    overview = analytics_service.get_overview(params)
    assert overview.total_records > 0
    assert overview.total_vehicles > 0
    assert overview.dominant_vehicle_category is not None
    assert len(overview.vehicle_categories) >= 3
    assert "Alankar Chowk" in overview.available_junctions


def test_analytics_hourly():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    hourly = analytics_service.get_hourly_analysis(params)
    assert len(hourly.hourly_data) == 24
    assert hourly.peak_hour is not None
    # Ensure unobserved hours are marked is_observed=False and volume=0
    unobserved = [h for h in hourly.hourly_data if not h.is_observed]
    for u in unobserved:
        assert u.total_volume == 0
        assert u.average_volume == 0.0


def test_analytics_daily():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    daily = analytics_service.get_daily_analysis(params)
    assert daily.total_dates >= 1
    assert daily.average_daily_volume > 0
    for dp in daily.daily_data:
        assert dp.total_volume > 0
        assert dp.intervals_count > 0


def test_analytics_junctions():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    junctions = analytics_service.get_junction_analysis(params)
    # Check that known Pune junctions are listed
    junc_names = [j.junction_name for j in junctions.junctions]
    assert "Alankar Chowk" in junc_names
    assert "Jehangir Chowk" in junc_names
    assert "RTO Chowk" in junc_names
    # Alankar Chowk should be marked observed
    alankar = next(j for j in junctions.junctions if j.junction_name == "Alankar Chowk")
    assert alankar.is_observed is True
    assert alankar.total_volume > 0


def test_analytics_vehicles():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    vehicles = analytics_service.get_vehicle_analysis(params)
    assert vehicles.total_vehicles > 0
    assert len(vehicles.categories) >= 3
    # Percentages should sum to ~100
    total_pct = sum(c.percentage for c in vehicles.categories)
    assert 99.0 <= total_pct <= 101.0


def test_analytics_heatmap():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    heatmap = analytics_service.get_heatmap_data(params)
    assert len(heatmap.dates) >= 1
    assert len(heatmap.hours) == 24
    assert len(heatmap.cells) == len(heatmap.dates) * 24
    observed_cells = [c for c in heatmap.cells if c.is_observed]
    assert len(observed_cells) > 0
    for oc in observed_cells:
        assert oc.volume is not None
        assert oc.intensity_level in ("low", "moderate", "high", "severe")


def test_analytics_directions():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    directions = analytics_service.get_directional_analysis(params)
    assert len(directions.directions) >= 1
    for d in directions.directions:
        assert d.total_volume > 0
        assert d.percentage > 0


def test_analytics_statistics():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    stats = analytics_service.get_statistical_analysis(params)
    assert stats.sample_size > 0
    assert "total_vehicles" in stats.metrics
    tot_metric = stats.metrics["total_vehicles"]
    assert tot_metric.mean > 0
    assert tot_metric.max >= tot_metric.min
    assert "correlation" in stats.disclaimer.lower()


def test_analytics_insights():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    insights = analytics_service.get_analytical_insights(params)
    assert len(insights.insights) >= 2
    # Check that at least one insight has numbers
    assert any(any(c.isdigit() for c in ins.metric_value) for ins in insights.insights)


def test_analytics_export_csv():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    csv_bytes, media_type, filename = analytics_service.export_data(params, export_format="csv")
    assert media_type == "text/csv"
    assert filename.endswith(".csv")
    assert b"timestamp" in csv_bytes or b"two_wheeler" in csv_bytes


def test_analytics_export_json():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    json_bytes, media_type, filename = analytics_service.export_data(params, export_format="json")
    assert media_type == "application/json"
    assert filename.endswith(".json")
    data = json.loads(json_bytes.decode("utf-8"))
    assert "overview" in data
    assert "hourly_analysis" in data
    assert "daily_analysis" in data


# =============================================================================
# API Endpoint Integration & Route Registration Tests
# =============================================================================
from app.main import app
from app.api.v1.endpoints.analytics import (
    get_overview,
    get_hourly_analysis,
    get_daily_analysis,
    get_junction_analysis,
    get_vehicle_analysis,
    get_heatmap,
    get_directions,
    get_statistics,
    get_insights,
    export_data,
)


def test_api_analytics_routes_registered():
    paths = app.openapi()["paths"]
    assert "/api/analytics/overview" in paths
    assert "/api/analytics/hourly" in paths
    assert "/api/analytics/daily" in paths
    assert "/api/analytics/junctions" in paths
    assert "/api/analytics/vehicles" in paths
    assert "/api/analytics/heatmap" in paths
    assert "/api/analytics/directions" in paths
    assert "/api/analytics/statistics" in paths
    assert "/api/analytics/insights" in paths
    assert "/api/analytics/export" in paths


def test_api_analytics_overview():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    data = get_overview(params)
    assert data.dataset_id == "pune-traffic"
    assert data.total_records > 0


def test_api_analytics_hourly():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    data = get_hourly_analysis(params)
    assert len(data.hourly_data) == 24


def test_api_analytics_daily():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    data = get_daily_analysis(params)
    assert len(data.daily_data) > 0


def test_api_analytics_junctions():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    data = get_junction_analysis(params)
    assert len(data.junctions) >= 3


def test_api_analytics_vehicles():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    data = get_vehicle_analysis(params)
    assert len(data.categories) >= 3


def test_api_analytics_heatmap():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    data = get_heatmap(params)
    assert hasattr(data, "quartiles")
    assert len(data.cells) > 0


def test_api_analytics_directions():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    data = get_directions(params)
    assert len(data.directions) > 0


def test_api_analytics_statistics():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    data = get_statistics(params)
    assert "total_vehicles" in data.metrics


def test_api_analytics_insights():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    data = get_insights(params)
    assert len(data.insights) > 0


def test_api_analytics_export_endpoints():
    params = AnalyticsFilterParams(dataset_id="pune-traffic")
    # CSV export
    r_csv = export_data(params, format="csv")
    assert r_csv.media_type == "text/csv"
    assert ".csv" in r_csv.headers.get("content-disposition", "")

    # JSON export
    r_json = export_data(params, format="json")
    assert r_json.media_type == "application/json"


