"""
TrafficSense AI Backend Verification Suite
Tests routing, health response schema, component status, and configuration.
"""
import sys
import os

backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

from app.main import app
from app.core.config import settings
from app.api.v1.endpoints.health import get_system_health
from app.api.v1.endpoints.traffic import get_traffic_telemetry_status
from app.api.v1.endpoints.forecast import get_forecast_pipeline_status
from app.api.v1.endpoints.datasets import get_datasets_status
from app.schemas.health import HealthResponse


def test_app_metadata():
    print("[1/5] Verifying FastAPI Application Configuration...")
    assert app.title == "TrafficSense AI"
    assert app.version == "0.1.0"
    assert settings.API_V1_STR == "/api/v1"
    print("  ✓ Metadata and settings match specification.")


def test_health_endpoint_logic():
    print("\n[2/5] Verifying GET /api/health implementation & schema...")
    health: HealthResponse = get_system_health()
    assert health.status == "healthy"
    assert health.service == "TrafficSense AI"
    assert health.version == "0.1.0"
    assert health.environment in ("development", "production", "test")
    assert health.uptime_seconds >= 0
    assert "api_gateway" in health.components
    assert health.components["api_gateway"].status == "operational"
    assert "forecasting_engine" in health.components
    print(f"  ✓ Health status: {health.status} ({health.service} v{health.version})")
    print(f"  ✓ Registered components: {', '.join(health.components.keys())}")


def test_route_registration():
    print("\n[3/5] Verifying Route Registrations on ASGI App...")
    routes = list(app.openapi()["paths"].keys())
    expected_routes = [
        "/",
        "/api/health",
        "/api/v1/health",
        "/api/v1/traffic/status",
        "/api/v1/forecast/status",
        "/api/v1/datasets/status",
    ]
    for r in expected_routes:
        assert r in routes, f"Expected route {r} not registered! Found: {routes}"
        print(f"  ✓ Route registered: {r}")


def test_modular_endpoints():
    print("\n[4/5] Verifying Modular Subsystem Endpoints...")
    traffic_status = get_traffic_telemetry_status()
    assert traffic_status["status"] == "ready"
    print(f"  ✓ Traffic Telemetry: {traffic_status['status']}")

    forecast_status = get_forecast_pipeline_status()
    assert "supported_horizons" in forecast_status
    print(f"  ✓ Forecasting Engine: {forecast_status['status']} (Horizons: {forecast_status['supported_horizons']})")

    datasets_status = get_datasets_status()
    assert datasets_status["status"] == "ready"
    print(f"  ✓ Dataset Management: {datasets_status['status']}")


def test_cors_configuration():
    print("\n[5/5] Verifying CORS and Middleware Configuration...")
    # Check that CORSMiddleware is in application middleware stack
    middleware_classes = [m.cls.__name__ for m in app.user_middleware]
    assert "CORSMiddleware" in middleware_classes
    print("  ✓ CORSMiddleware successfully configured for local development.")


def main():
    print("=" * 60)
    print(" TRAFFICSENSE AI — BACKEND HEALTH & ARCHITECTURE TEST ")
    print("=" * 60)
    test_app_metadata()
    test_health_endpoint_logic()
    test_route_registration()
    test_modular_endpoints()
    test_cors_configuration()
    print("=" * 60)
    print(" ALL BACKEND VERIFICATION CHECKS PASSED SUCCESSFULLY! ")
    print("=" * 60)


if __name__ == "__main__":
    main()
