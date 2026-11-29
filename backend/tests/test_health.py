import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.core.config import settings
from app.api.v1.endpoints.health import get_system_health
from app.api.v1.endpoints.traffic import get_traffic_telemetry_status
from app.api.v1.endpoints.forecast import get_forecast_pipeline_status
from app.api.v1.endpoints.datasets import get_datasets_status


def test_app_configuration():
    assert app.title == "TrafficSense AI"
    assert settings.API_V1_STR == "/api/v1"


def test_health_check_payload():
    health = get_system_health()
    assert health.status == "healthy"
    assert health.service == "TrafficSense AI"
    assert health.version == "0.1.0"
    assert "api_gateway" in health.components
    assert health.components["api_gateway"].status == "operational"
    assert health.components["forecasting_engine"].status in ("operational", "initialized")


def test_routes_registered():
    route_paths = list(app.openapi()["paths"].keys())
    assert "/api/health" in route_paths
    assert "/api/v1/health" in route_paths
    assert "/api/v1/traffic/status" in route_paths
    assert "/api/v1/forecast/status" in route_paths
    assert "/api/v1/datasets/status" in route_paths


def test_modular_status_endpoints():
    traffic = get_traffic_telemetry_status()
    assert traffic["status"] == "ready"

    forecast = get_forecast_pipeline_status()
    assert "supported_horizons" in forecast

    datasets = get_datasets_status()
    assert datasets["status"] == "ready"


def test_cors_middleware():
    middleware_names = [m.cls.__name__ for m in app.user_middleware]
    assert "CORSMiddleware" in middleware_names
