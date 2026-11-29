"""
Unit and Integration Tests for Phase 4: Machine Learning & Traffic Forecasting Engine
"""
import pytest
import numpy as np

from ml.metrics import compute_metrics
from ml.data_prep import ml_data_service
from ml.models import BaselineModel, ARIMAModel, XGBoostModel, LightGBMModel
from ml.model_registry import model_registry
from ml.forecasting_engine import forecasting_engine


# -----------------------------------------------------------------------------
# 1. Metric calculation tests
# -----------------------------------------------------------------------------
def test_metrics_calculation():
    y_true = np.array([100.0, 150.0, 200.0, 0.0])
    y_pred = np.array([110.0, 140.0, 210.0, 5.0])
    m = compute_metrics(y_true, y_pred)
    assert m["mae"] == 8.75
    assert m["rmse"] > 0
    assert 0 <= m["wape"] <= 1.0
    assert "r2" in m


def test_metrics_empty():
    m = compute_metrics(np.array([]), np.array([]))
    assert np.isnan(m["mae"])


def test_metrics_non_negative_clipping():
    # Negative predictions must be clipped to zero before evaluation
    y_true = np.array([10.0, 20.0])
    y_pred = np.array([-5.0, 15.0])  # -5 should be clipped to 0
    m = compute_metrics(y_true, y_pred)
    # diffs: |10 - 0| = 10, |20 - 15| = 5 -> mae = 7.5
    assert m["mae"] == 7.5


# -----------------------------------------------------------------------------
# 2. Data preparation tests
# -----------------------------------------------------------------------------
def test_data_preparation_service():
    df, meta = ml_data_service.load_and_prepare()
    assert len(df) > 0
    assert meta["real_observations"] == 5
    assert meta["synthetic_observations"] > 0
    assert "parsed_timestamp" in df.columns
    assert "total_vehicles" in df.columns
    assert "lag_1" in df.columns
    assert "hour_sin" in df.columns
    assert "hour_cos" in df.columns


def test_chronological_split():
    df, _ = ml_data_service.load_and_prepare()
    train, val, test = ml_data_service.chronological_split(df, 0.7, 0.15)
    assert len(train) + len(val) + len(test) == len(df)
    # Check strict time order
    assert train["parsed_timestamp"].max() <= val["parsed_timestamp"].min()
    assert val["parsed_timestamp"].max() <= test["parsed_timestamp"].min()


# -----------------------------------------------------------------------------
# 3. Model tests
# -----------------------------------------------------------------------------
def test_baseline_models():
    df, _ = ml_data_service.load_and_prepare()
    train, val, test = ml_data_service.chronological_split(df)
    s_train = train["total_vehicles"].astype(float)
    s_val = val["total_vehicles"].astype(float)
    s_test = test["total_vehicles"].astype(float)

    # Persistence
    p = BaselineModel("persistence").fit(s_train, s_val)
    preds = p.predict(steps=4)
    assert len(preds) == 4
    assert np.all(preds >= 0)
    test_m = p.evaluate_test(s_test, s_train)
    assert "mae" in test_m

    # Hist avg
    h = BaselineModel("hist_avg").fit(s_train, s_val)
    h_preds = h.predict(steps=4)
    assert len(h_preds) == 4
    assert np.all(h_preds >= 0)


def test_arima_model():
    df, _ = ml_data_service.load_and_prepare()
    train, val, test = ml_data_service.chronological_split(df)
    s_train = train["total_vehicles"].astype(float)
    s_val = val["total_vehicles"].astype(float)
    s_test = test["total_vehicles"].astype(float)

    arima = ARIMAModel(order=(1, 0, 1)).fit(s_train, s_val)
    preds = arima.predict(steps=4)
    assert len(preds) == 4
    assert np.all(preds >= 0)
    test_m = arima.evaluate_test(s_test, s_train)
    assert "mae" in test_m


def test_xgboost_model():
    df, _ = ml_data_service.load_and_prepare()
    train, val, test = ml_data_service.chronological_split(df)
    xgb_m = XGBoostModel().fit(train, val)
    preds = xgb_m.predict(steps=4)
    assert len(preds) == 4
    assert np.all(preds >= 0)
    test_m = xgb_m.evaluate_test(test)
    assert "mae" in test_m


def test_lightgbm_model():
    df, _ = ml_data_service.load_and_prepare()
    train, val, test = ml_data_service.chronological_split(df)
    lgb_m = LightGBMModel().fit(train, val)
    preds = lgb_m.predict(steps=4)
    assert len(preds) == 4
    assert np.all(preds >= 0)
    test_m = lgb_m.evaluate_test(test)
    assert "mae" in test_m


# -----------------------------------------------------------------------------
# 4. Model registry tests
# -----------------------------------------------------------------------------
def test_model_registry():
    models = model_registry.list_models()
    assert len(models) >= 1
    # Check that filesystem paths are sanitized (no artifact_path in list)
    for m in models:
        assert "artifact_path" not in m
        assert "model_id" in m
        assert "model_type" in m

    best = model_registry.get_best_model()
    assert best is not None
    assert "model_id" in best


# -----------------------------------------------------------------------------
# 5. Forecasting engine tests
# -----------------------------------------------------------------------------
def test_forecasting_engine_predict_15m():
    res = forecasting_engine.predict(
        junction="Alankar Chowk",
        camera_id="CAM_ALANKAR_01",
        direction="Northbound",
        horizon="15m",
    )
    assert res["supported"] is True
    assert len(res["forecast_values"]) == 1
    assert len(res["forecast_timestamps"]) == 1
    assert res["forecast_values"][0] >= 0
    assert len(res["historical_context"]) > 0


def test_forecasting_engine_predict_1h():
    res = forecasting_engine.predict(
        junction="Alankar Chowk",
        camera_id="CAM_ALANKAR_01",
        direction="Northbound",
        horizon="1h",
    )
    assert res["supported"] is True
    assert len(res["forecast_values"]) == 4  # 4 * 15 min = 1 hour
    assert len(res["forecast_timestamps"]) == 4


def test_forecasting_engine_unsupported_horizon():
    res = forecasting_engine.predict(
        junction="Alankar Chowk",
        camera_id="CAM_ALANKAR_01",
        direction="Northbound",
        horizon="99h",
    )
    assert res["supported"] is False


def test_forecasting_engine_available_horizons():
    res = forecasting_engine.get_available_horizons()
    assert "horizons" in res
    assert len(res["horizons"]) >= 4


def test_forecasting_engine_compare_models():
    res = forecasting_engine.compare_models(
        junction="Alankar Chowk",
        camera_id="CAM_ALANKAR_01",
        direction="Northbound",
    )
    assert "models" in res
    assert len(res["models"]) >= 1
    assert res["best_model_id"] is not None


# -----------------------------------------------------------------------------
# 6. FastAPI endpoint integration & route registration tests
# -----------------------------------------------------------------------------
from app.main import app
from app.api.v1.endpoints.ml import (
    list_models,
    get_model_performance,
    get_training_status,
)
from app.api.v1.endpoints.forecast import (
    get_forecast_pipeline_status,
    get_available_horizons,
    compare_models,
    predict_traffic,
)
from app.schemas.ml import PredictRequest


def test_api_ml_routes_registered():
    paths = app.openapi()["paths"]
    assert "/api/ml/models" in paths
    assert "/api/ml/models/performance" in paths
    assert "/api/ml/training/status" in paths
    assert "/api/forecast/status" in paths
    assert "/api/forecast/predict" in paths
    assert "/api/forecast/compare" in paths
    assert "/api/forecast/available-horizons" in paths


def test_api_ml_models():
    data = list_models(model_type=None)
    assert data.total_models >= 1
    assert len(data.models) >= 1


def test_api_ml_performance():
    data = get_model_performance(junction=None, camera_id=None)
    assert len(data.models) >= 1
    assert data.total_models >= 1


def test_api_ml_training_status():
    data = get_training_status()
    assert data.status in ("idle", "running", "completed", "failed")


def test_api_forecast_status():
    data = get_forecast_pipeline_status()
    assert data["status"] == "ready"


def test_api_forecast_available_horizons():
    data = get_available_horizons(camera_id=None, junction=None)
    assert len(data.horizons) >= 4


def test_api_forecast_compare():
    data = compare_models(camera_id="CAM_ALANKAR_01", junction="Alankar Chowk", direction="Northbound")
    assert len(data.models) >= 1
    assert data.best_model_id is not None


def test_api_forecast_predict():
    payload = PredictRequest(
        junction="Alankar Chowk",
        camera_id="CAM_ALANKAR_01",
        direction="Northbound",
        horizon="30m",
    )
    data = predict_traffic(payload)
    assert data.supported is True
    assert len(data.forecast_values) == 2  # 30m = 2 steps

