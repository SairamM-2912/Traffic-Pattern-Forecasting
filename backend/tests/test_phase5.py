"""
Unit and Integration Tests for Phase 5: Advanced Forecast Analysis, Congestion Intelligence & Smart Alerts
"""
import pytest
from ml.evaluation_service import evaluation_service
from ml.congestion_service import congestion_service
from ml.alert_service import alert_service
from ml.map_service import map_service
from ml.forecast_viz_service import forecast_viz_service


# -----------------------------------------------------------------------------
# 1. Forecast Evaluation Tests
# -----------------------------------------------------------------------------
def test_evaluation_summary():
    summary = evaluation_service.get_evaluation_summary()
    assert summary.overall_metrics.mae > 0
    assert summary.overall_metrics.rmse > 0
    assert summary.reliability_score >= 0 and summary.reliability_score <= 100
    assert summary.reliability_label in ("High", "Moderate", "Low", "Provisional")
    assert summary.underprediction_count + summary.overprediction_count <= summary.overall_metrics.sample_size


def test_residual_analysis():
    residuals = evaluation_service.get_residual_analysis()
    assert len(residuals.residual_samples) > 0
    assert residuals.underprediction_pct + residuals.overprediction_pct + residuals.exact_pct >= 99.0


def test_by_junction_performance():
    items = evaluation_service.get_by_junction_performance()
    assert len(items) >= 1
    for it in items:
        assert it.metrics.mae >= 0
        assert it.reliability_score >= 0


def test_by_horizon_performance():
    resp = evaluation_service.get_by_horizon_performance()
    assert len(resp.horizons) == 4
    # Error should generally increase with larger horizon steps
    h15 = next(h for h in resp.horizons if h.horizon == "15m")
    h1h = next(h for h in resp.horizons if h.horizon == "1h")
    assert h1h.mae >= h15.mae


def test_error_distribution():
    dist = evaluation_service.get_error_distribution()
    assert len(dist.error_distribution) == 5
    total_pct = sum(b.percentage for b in dist.error_distribution)
    assert 99.0 <= total_pct <= 101.0


# -----------------------------------------------------------------------------
# 2. Congestion Intelligence Tests
# -----------------------------------------------------------------------------
def test_congestion_thresholds():
    t_resp = congestion_service.get_thresholds()
    assert len(t_resp.thresholds) >= 3
    for t in t_resp.thresholds:
        assert t.low_cutoff < t.moderate_cutoff < t.high_cutoff


def test_congestion_classification():
    t = congestion_service.get_threshold_for_junction("Alankar Chowk")
    # Low
    lvl, rnk = congestion_service.classify_volume(t.low_cutoff - 5, t)
    assert lvl == "LOW" and rnk == 0
    # Moderate
    lvl, rnk = congestion_service.classify_volume(t.low_cutoff + 5, t)
    assert lvl == "MODERATE" and rnk == 1
    # High
    lvl, rnk = congestion_service.classify_volume(t.moderate_cutoff + 5, t)
    assert lvl == "HIGH" and rnk == 2
    # Severe
    lvl, rnk = congestion_service.classify_volume(t.high_cutoff + 10, t)
    assert lvl == "SEVERE" and rnk == 3


def test_analyze_forecast_congestion():
    c_res = congestion_service.analyze_forecast_congestion(junction="Alankar Chowk", horizon="1h")
    assert c_res.junction == "Alankar Chowk"
    assert len(c_res.intervals) == 4
    assert c_res.congestion_trend in ("INCREASING", "DECREASING", "STABLE")
    assert "thresholds_used" in c_res.evidence


# -----------------------------------------------------------------------------
# 3. Smart Alerts Tests
# -----------------------------------------------------------------------------
def test_alert_generation_and_duplicate_prevention():
    new_alerts = alert_service.generate_alerts_from_forecasts()
    assert isinstance(new_alerts, list)
    # Generate again immediately; duplicate-prevention should prevent duplicate creation
    second_pass = alert_service.generate_alerts_from_forecasts()
    # New alerts count should be 0 because all keys are already active
    assert len(second_pass) == 0


def test_alert_lifecycle():
    resp = alert_service.list_alerts()
    assert resp.total_alerts > 0
    target_alert = resp.alerts[0]
    aid = target_alert.alert_id

    # Acknowledge
    ack = alert_service.acknowledge_alert(aid, notes="Verified by operator")
    assert ack is not None
    assert ack.status == "acknowledged"
    assert ack.acknowledged_at is not None

    # Resolve
    res = alert_service.resolve_alert(aid, notes="Flow returned to normal")
    assert res is not None
    assert res.status == "resolved"
    assert res.resolved_at is not None


# -----------------------------------------------------------------------------
# 4. Traffic Map Tests
# -----------------------------------------------------------------------------
def test_map_junctions():
    m_resp = map_service.get_all_junctions()
    assert m_resp.total_junctions == 3
    alankar = next(j for j in m_resp.junctions if "alankar" in j.junction_name.lower())
    assert alankar.has_verified_coordinates is True
    # Real Pune coordinates
    assert 18.5 <= alankar.latitude <= 18.6
    assert 73.8 <= alankar.longitude <= 73.9


def test_map_junction_by_id():
    junc = map_service.get_junction_by_id("junc_alankar_chowk")
    assert junc is not None
    assert junc.junction_name == "Alankar Chowk"


# -----------------------------------------------------------------------------
# 5. Forecast Visualization Tests
# -----------------------------------------------------------------------------
def test_forecast_timeline():
    tl = forecast_viz_service.get_forecast_timeline(junction="Alankar Chowk", horizon="1h")
    assert len(tl.timeline) > 4
    assert tl.thresholds.high_cutoff > 0


def test_forecast_junction_comparison():
    jc = forecast_viz_service.get_junction_comparison(horizon="1h")
    assert len(jc.junctions) == 3


def test_forecast_heatmap():
    hm = forecast_viz_service.get_forecast_heatmap(horizon="1h")
    assert len(hm.cells) == 12  # 3 junctions * 4 steps


# -----------------------------------------------------------------------------
# 6. API Endpoint Integration & Route Registration Tests
# -----------------------------------------------------------------------------
from app.main import app
from app.api.v1.endpoints.evaluation import (
    get_evaluation_summary,
    get_error_distribution,
)
from app.api.v1.endpoints.congestion import (
    get_thresholds,
    get_congestion_forecast,
)
from app.api.v1.endpoints.alerts import get_alerts
from app.api.v1.endpoints.map import get_map_junctions
from app.api.v1.endpoints.forecast import (
    get_forecast_timeline,
    get_forecast_heatmap,
    get_junction_comparison,
)

def test_api_route_registrations():
    paths = app.openapi()["paths"]
    assert "/api/evaluation/summary" in paths
    assert "/api/evaluation/errors" in paths
    assert "/api/congestion/thresholds" in paths
    assert "/api/congestion/forecast" in paths
    assert "/api/alerts" in paths
    assert "/api/map/junctions" in paths
    assert "/api/forecast/timeline" in paths
    assert "/api/forecast/heatmap" in paths
    assert "/api/forecast/junction-comparison" in paths


def test_api_evaluation_summary():
    res = get_evaluation_summary(camera_id="CAM_ALANKAR_01", junction="Alankar Chowk", direction="Northbound")
    assert res.reliability_score >= 0
    assert res.overall_metrics.mae > 0


def test_api_evaluation_errors():
    res = get_error_distribution(camera_id="CAM_ALANKAR_01", junction="Alankar Chowk", direction="Northbound")
    assert len(res.error_distribution) > 0


def test_api_congestion_thresholds():
    res = get_thresholds()
    assert len(res.thresholds) >= 3


def test_api_congestion_forecast():
    res = get_congestion_forecast(junction="Alankar Chowk", camera_id="CAM_ALANKAR_01", direction="Northbound", horizon="1h")
    assert len(res.intervals) == 4
    assert res.current_status in ("LOW", "MODERATE", "HIGH", "SEVERE")


def test_api_alerts_list():
    res = get_alerts(junction=None, severity=None, category=None, status=None)
    assert hasattr(res, "alerts")
    assert res.total_alerts >= 0


def test_api_map_junctions():
    res = get_map_junctions()
    assert res.total_junctions == 3
    assert len(res.junctions) == 3


def test_api_forecast_timeline():
    res = get_forecast_timeline(junction="Alankar Chowk", camera_id="CAM_ALANKAR_01", direction="Northbound", horizon="1h")
    assert len(res.timeline) > 4
    assert res.thresholds.high_cutoff > 0


def test_api_forecast_heatmap():
    res = get_forecast_heatmap(horizon="1h")
    assert len(res.cells) == 12


def test_api_forecast_junction_comparison():
    res = get_junction_comparison(horizon="1h")
    assert len(res.junctions) == 3

