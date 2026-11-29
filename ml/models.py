"""
TrafficSense AI – All Forecasting Models
==========================================
Modular model classes:
  BaselineModel   – last-observation persistence + historical average
  ARIMAModel      – statsmodels ARIMA
  XGBoostModel    – XGBoost regressor with recursive multi-step
  LightGBMModel   – LightGBM regressor with recursive multi-step

Each class:
  • trains on a chronological split
  • evaluates on val and test sets
  • computes MAE, RMSE, WAPE, R²
  • persists artifacts via ModelRegistry
  • documents limitations honestly
"""
from __future__ import annotations

import logging
import time
import warnings
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from ml.metrics import compute_metrics
from ml.model_registry import model_registry

logger = logging.getLogger("trafficsense.ml.models")

FEATURE_COLS = [
    "hour_sin", "hour_cos", "dow_sin", "dow_cos",
    "is_weekend", "is_peak_hour", "time_slot",
    "lag_1", "lag_2", "lag_4",
    "roll_mean_3", "roll_mean_6", "roll_mean_12",
    "roll_std_3", "roll_std_6", "roll_std_12",
]
TARGET_COL = "total_vehicles"


# ===========================================================================
# 1. BASELINE MODEL
# ===========================================================================
class BaselineModel:
    """
    Two baselines:
      • Persistence   – predict = last observed value (1-step lag).
      • HistAvg       – predict = mean of all training observations.
    """
    name = "baseline"

    def __init__(self, model_subtype: str = "persistence"):
        assert model_subtype in ("persistence", "hist_avg"), "Unknown subtype"
        self.subtype = model_subtype
        self._mean: Optional[float] = None
        self._last_val: Optional[float] = None
        self.train_metrics: Dict = {}
        self.val_metrics: Dict = {}
        self.test_metrics: Dict = {}
        self.train_duration_s: float = 0.0

    def fit(self, train: pd.Series, val: pd.Series) -> "BaselineModel":
        t0 = time.perf_counter()
        self._mean = float(train.mean())
        self._last_val = float(train.iloc[-1])

        # Evaluate on train (not very meaningful for persistence but kept for completeness)
        y_train = train.values[1:]
        pred_train = train.values[:-1]  # persistence
        if self.subtype == "hist_avg":
            pred_train = np.full_like(y_train, float(np.mean(train.values[:-1])), dtype=float)
        self.train_metrics = compute_metrics(y_train, pred_train, self.name)

        # Evaluate on val
        val_pred = self._predict_series(val, train)
        self.val_metrics = compute_metrics(val.values, val_pred, self.name)

        self.train_duration_s = round(time.perf_counter() - t0, 4)
        return self

    def predict(self, steps: int) -> np.ndarray:
        if self.subtype == "persistence":
            return np.full(steps, self._last_val if self._last_val is not None else 0.0)
        return np.full(steps, self._mean if self._mean is not None else 0.0)

    def evaluate_test(self, test: pd.Series, train: pd.Series) -> Dict:
        pred = self._predict_series(test, train)
        self.test_metrics = compute_metrics(test.values, pred, self.name)
        return self.test_metrics

    def _predict_series(self, target: pd.Series, context: pd.Series) -> np.ndarray:
        if self.subtype == "persistence":
            # predict i-th step = (i-1)-th value from context + previous predictions
            prev = float(context.iloc[-1])
            preds = []
            for v in target.values:
                preds.append(prev)
                prev = v  # use actual for in-sample; for out-of-sample use prev pred
            return np.array(preds, dtype=float)
        # hist_avg
        m = float(context.mean())
        return np.full(len(target), m, dtype=float)

    def save(self, camera_id: str, junction: str, direction: str) -> str:
        model_id = f"baseline_{self.subtype}_{camera_id}_{junction}_{direction}".replace(
            " ", "_"
        ).lower()
        data = {
            "subtype": self.subtype,
            "mean": self._mean,
            "last_val": self._last_val,
        }
        meta = {
            "model_subtype": self.subtype,
            "camera_id": camera_id,
            "junction": junction,
            "direction": direction,
            "train_duration_s": self.train_duration_s,
            "train_metrics": self.train_metrics,
            "val_metrics": self.val_metrics,
            "test_metrics": self.test_metrics,
            "supported_horizons": ["15m", "30m", "1h", "24h"],
            "trained_at": datetime.now(timezone.utc).isoformat(),
        }
        return model_registry.save_json_model(data, "baseline", model_id, meta)


# ===========================================================================
# 2. ARIMA MODEL
# ===========================================================================
class ARIMAModel:
    """
    Statsmodels ARIMA for univariate traffic series.
    Auto-selects order based on series length.
    Falls back gracefully if series is too short.
    """
    name = "arima"
    MIN_OBSERVATIONS = 20

    def __init__(self, order: Tuple[int, int, int] = (1, 0, 1)):
        self.order = order
        self._fitted_model = None
        self._fitted_values: Optional[np.ndarray] = None
        self._last_obs: Optional[pd.Series] = None
        self.train_metrics: Dict = {}
        self.val_metrics: Dict = {}
        self.test_metrics: Dict = {}
        self.train_duration_s: float = 0.0
        self.limitation: Optional[str] = None

    def fit(self, train: pd.Series, val: pd.Series) -> "ARIMAModel":
        t0 = time.perf_counter()
        self._last_obs = train.copy()

        if len(train) < self.MIN_OBSERVATIONS:
            self.limitation = (
                f"ARIMA requires ≥{self.MIN_OBSERVATIONS} observations; "
                f"only {len(train)} available in training set. "
                "Using persistence fallback for ARIMA slots."
            )
            logger.warning(self.limitation)
            self._fitted_model = None
            # Fall back: use mean for in-sample fit metrics
            mean_pred = np.full(len(train), float(train.mean()))
            self.train_metrics = compute_metrics(train.values, mean_pred, self.name)
            val_pred = np.full(len(val), float(train.mean()))
            self.val_metrics = compute_metrics(val.values, val_pred, self.name)
            self.train_duration_s = round(time.perf_counter() - t0, 4)
            return self

        try:
            from statsmodels.tsa.arima.model import ARIMA as SM_ARIMA

            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                sm = SM_ARIMA(train.values, order=self.order).fit()
            self._fitted_model = sm
            # In-sample
            fitted_vals = np.clip(sm.fittedvalues, 0, None)
            self.train_metrics = compute_metrics(train.values, fitted_vals, self.name)
            # Val forecast
            val_pred = self._forecast_steps(len(val))
            self.val_metrics = compute_metrics(val.values, val_pred, self.name)
        except Exception as e:
            self.limitation = f"ARIMA fitting failed: {e}. Using mean fallback."
            logger.warning(self.limitation)
            self._fitted_model = None
            m = float(train.mean())
            self.train_metrics = compute_metrics(train.values, np.full(len(train), m), self.name)
            self.val_metrics = compute_metrics(val.values, np.full(len(val), m), self.name)

        self.train_duration_s = round(time.perf_counter() - t0, 4)
        return self

    def predict(self, steps: int) -> np.ndarray:
        return self._forecast_steps(steps)

    def evaluate_test(self, test: pd.Series, train: pd.Series) -> Dict:
        pred = self._forecast_steps(len(test))
        self.test_metrics = compute_metrics(test.values, pred, self.name)
        return self.test_metrics

    def _forecast_steps(self, steps: int) -> np.ndarray:
        if self._fitted_model is None:
            mean_val = float(self._last_obs.mean()) if self._last_obs is not None else 0.0
            return np.clip(np.full(steps, mean_val), 0, None)
        try:
            fc = self._fitted_model.forecast(steps=steps)
            return np.clip(fc, 0, None)
        except Exception:
            mean_val = float(self._last_obs.mean()) if self._last_obs is not None else 0.0
            return np.clip(np.full(steps, mean_val), 0, None)

    def save(self, camera_id: str, junction: str, direction: str) -> str:
        model_id = f"arima_{camera_id}_{junction}_{direction}".replace(" ", "_").lower()
        # Save ARIMA via joblib (statsmodels fitted result supports pickle)
        data = {
            "order": self.order,
            "limitation": self.limitation,
            "last_obs_mean": float(self._last_obs.mean()) if self._last_obs is not None else None,
            "last_obs_tail": self._last_obs.tail(10).tolist() if self._last_obs is not None else [],
        }
        meta = {
            "model_subtype": "arima",
            "order": self.order,
            "camera_id": camera_id,
            "junction": junction,
            "direction": direction,
            "limitation": self.limitation,
            "train_duration_s": self.train_duration_s,
            "train_metrics": self.train_metrics,
            "val_metrics": self.val_metrics,
            "test_metrics": self.test_metrics,
            "supported_horizons": ["15m", "30m", "1h"],
            "trained_at": datetime.now(timezone.utc).isoformat(),
        }
        # Save fitted model separately via joblib
        try:
            if self._fitted_model is not None:
                import joblib
                arima_path = (
                    Path(__file__).parent / "saved_models" / "arima" / f"{model_id}_fitted.joblib"
                )
                joblib.dump(self._fitted_model, arima_path)
        except Exception as e:
            logger.warning("Could not save ARIMA fitted model: %s", e)
        return model_registry.save_json_model(data, "arima", model_id, meta)


# ===========================================================================
# 3. XGBOOST MODEL
# ===========================================================================
class XGBoostModel:
    """XGBoost regressor with recursive multi-step forecasting."""
    name = "xgboost"
    MIN_OBSERVATIONS = 25

    def __init__(self):
        self._model = None
        self._feature_cols: List[str] = []
        self._last_window: Optional[pd.DataFrame] = None
        self.train_metrics: Dict = {}
        self.val_metrics: Dict = {}
        self.test_metrics: Dict = {}
        self.train_duration_s: float = 0.0
        self.limitation: Optional[str] = None

    def fit(
        self,
        train_df: pd.DataFrame,
        val_df: pd.DataFrame,
        feature_cols: Optional[List[str]] = None,
    ) -> "XGBoostModel":
        t0 = time.perf_counter()
        self._feature_cols = feature_cols or FEATURE_COLS

        # Drop rows with NaN in features (lag rows at start of series)
        avail_cols = [c for c in self._feature_cols if c in train_df.columns]
        self._feature_cols = avail_cols

        train_clean = train_df[avail_cols + [TARGET_COL]].dropna()

        if len(train_clean) < self.MIN_OBSERVATIONS:
            self.limitation = (
                f"XGBoost requires ≥{self.MIN_OBSERVATIONS} clean training rows; "
                f"only {len(train_clean)} available after dropping NaN lag rows."
            )
            logger.warning(self.limitation)
            self._model = None
            m = float(train_clean[TARGET_COL].mean()) if len(train_clean) > 0 else 0.0
            self.train_metrics = compute_metrics(train_clean[TARGET_COL].values, np.full(len(train_clean), m), self.name)
            val_clean = val_df[avail_cols + [TARGET_COL]].dropna()
            self.val_metrics = compute_metrics(val_clean[TARGET_COL].values, np.full(len(val_clean), m), self.name)
            self.train_duration_s = round(time.perf_counter() - t0, 4)
            return self

        try:
            import xgboost as xgb

            X_train = train_clean[avail_cols].values
            y_train = train_clean[TARGET_COL].values

            self._model = xgb.XGBRegressor(
                n_estimators=200,
                max_depth=4,
                learning_rate=0.05,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=42,
                n_jobs=-1,
                verbosity=0,
            )
            self._model.fit(X_train, y_train)

            # Save last window for recursive forecasting
            self._last_window = train_df.tail(20).copy()

            # Evaluate train
            y_pred_train = np.clip(self._model.predict(X_train), 0, None)
            self.train_metrics = compute_metrics(y_train, y_pred_train, self.name)

            # Evaluate val
            val_clean = val_df[avail_cols + [TARGET_COL]].dropna()
            if len(val_clean) > 0:
                X_val = val_clean[avail_cols].values
                y_val = val_clean[TARGET_COL].values
                y_pred_val = np.clip(self._model.predict(X_val), 0, None)
                self.val_metrics = compute_metrics(y_val, y_pred_val, self.name)

        except Exception as e:
            self.limitation = f"XGBoost training failed: {e}"
            logger.warning(self.limitation)
            self._model = None
            m = float(train_clean[TARGET_COL].mean())
            self.train_metrics = compute_metrics(train_clean[TARGET_COL].values, np.full(len(train_clean), m), self.name)

        self.train_duration_s = round(time.perf_counter() - t0, 4)
        return self

    def predict(self, steps: int, context_df: Optional[pd.DataFrame] = None) -> np.ndarray:
        if self._model is None:
            return np.zeros(steps, dtype=float)
        window = (context_df if context_df is not None else self._last_window).copy()
        return self._recursive_forecast(window, steps)

    def evaluate_test(self, test_df: pd.DataFrame) -> Dict:
        if self._model is None:
            m = 0.0
            self.test_metrics = compute_metrics(
                test_df[TARGET_COL].values, np.full(len(test_df), m), self.name
            )
            return self.test_metrics
        test_clean = test_df[self._feature_cols + [TARGET_COL]].dropna()
        if len(test_clean) == 0:
            self.test_metrics = {"mae": float("nan"), "rmse": float("nan"), "wape": float("nan"), "r2": float("nan")}
            return self.test_metrics
        X_test = test_clean[self._feature_cols].values
        y_test = test_clean[TARGET_COL].values
        y_pred = np.clip(self._model.predict(X_test), 0, None)
        self.test_metrics = compute_metrics(y_test, y_pred, self.name)
        return self.test_metrics

    def _recursive_forecast(self, window: pd.DataFrame, steps: int) -> np.ndarray:
        """Single-step recursive multi-step forecast."""
        predictions = []
        for _ in range(steps):
            row = window.tail(1).copy()
            avail = [c for c in self._feature_cols if c in row.columns]
            X = row[avail].values
            if X.shape[1] < len(self._feature_cols):
                # Pad missing with 0
                padded = np.zeros((1, len(self._feature_cols)))
                padded[:, :X.shape[1]] = X
                X = padded
            try:
                pred = float(np.clip(self._model.predict(X)[0], 0, None))
            except Exception:
                pred = 0.0
            predictions.append(pred)
            # Advance window (simplified – update lag_1)
            new_row = row.copy()
            new_row["lag_1"] = pred
            new_row["total_vehicles"] = pred
            window = pd.concat([window, new_row], ignore_index=True)
        return np.array(predictions, dtype=float)

    def save(self, camera_id: str, junction: str, direction: str) -> str:
        model_id = f"xgboost_{camera_id}_{junction}_{direction}".replace(" ", "_").lower()
        meta = {
            "model_subtype": "xgboost",
            "camera_id": camera_id,
            "junction": junction,
            "direction": direction,
            "feature_cols": self._feature_cols,
            "limitation": self.limitation,
            "train_duration_s": self.train_duration_s,
            "train_metrics": self.train_metrics,
            "val_metrics": self.val_metrics,
            "test_metrics": self.test_metrics,
            "supported_horizons": ["15m", "30m", "1h"],
            "trained_at": datetime.now(timezone.utc).isoformat(),
        }
        return model_registry.save_model(self._model, "xgboost", model_id, meta)


# ===========================================================================
# 4. LIGHTGBM MODEL
# ===========================================================================
class LightGBMModel:
    """LightGBM regressor – same interface as XGBoostModel."""
    name = "lightgbm"
    MIN_OBSERVATIONS = 25

    def __init__(self):
        self._model = None
        self._feature_cols: List[str] = []
        self._last_window: Optional[pd.DataFrame] = None
        self.train_metrics: Dict = {}
        self.val_metrics: Dict = {}
        self.test_metrics: Dict = {}
        self.train_duration_s: float = 0.0
        self.limitation: Optional[str] = None

    def fit(
        self,
        train_df: pd.DataFrame,
        val_df: pd.DataFrame,
        feature_cols: Optional[List[str]] = None,
    ) -> "LightGBMModel":
        t0 = time.perf_counter()
        self._feature_cols = feature_cols or FEATURE_COLS
        avail_cols = [c for c in self._feature_cols if c in train_df.columns]
        self._feature_cols = avail_cols

        train_clean = train_df[avail_cols + [TARGET_COL]].dropna()

        if len(train_clean) < self.MIN_OBSERVATIONS:
            self.limitation = (
                f"LightGBM requires ≥{self.MIN_OBSERVATIONS} clean rows; "
                f"only {len(train_clean)} available."
            )
            logger.warning(self.limitation)
            self._model = None
            m = float(train_clean[TARGET_COL].mean()) if len(train_clean) > 0 else 0.0
            self.train_metrics = compute_metrics(train_clean[TARGET_COL].values, np.full(len(train_clean), m), self.name)
            val_clean = val_df[avail_cols + [TARGET_COL]].dropna()
            self.val_metrics = compute_metrics(val_clean[TARGET_COL].values, np.full(len(val_clean), m), self.name)
            self.train_duration_s = round(time.perf_counter() - t0, 4)
            return self

        try:
            import lightgbm as lgb

            X_train = train_clean[avail_cols].values
            y_train = train_clean[TARGET_COL].values
            val_clean = val_df[avail_cols + [TARGET_COL]].dropna()
            X_val = val_clean[avail_cols].values if len(val_clean) > 0 else X_train[-5:]
            y_val = val_clean[TARGET_COL].values if len(val_clean) > 0 else y_train[-5:]

            self._model = lgb.LGBMRegressor(
                n_estimators=200,
                max_depth=4,
                learning_rate=0.05,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=42,
                n_jobs=-1,
                verbose=-1,
            )
            self._model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                callbacks=[lgb.early_stopping(20, verbose=False), lgb.log_evaluation(-1)],
            )
            self._last_window = train_df.tail(20).copy()

            y_pred_train = np.clip(self._model.predict(X_train), 0, None)
            self.train_metrics = compute_metrics(y_train, y_pred_train, self.name)

            if len(val_clean) > 0:
                y_pred_val = np.clip(self._model.predict(X_val), 0, None)
                self.val_metrics = compute_metrics(y_val, y_pred_val, self.name)

        except Exception as e:
            self.limitation = f"LightGBM training failed: {e}"
            logger.warning(self.limitation)
            self._model = None
            m = float(train_clean[TARGET_COL].mean()) if len(train_clean) > 0 else 0.0
            self.train_metrics = compute_metrics(train_clean[TARGET_COL].values, np.full(len(train_clean), m), self.name)

        self.train_duration_s = round(time.perf_counter() - t0, 4)
        return self

    def predict(self, steps: int, context_df: Optional[pd.DataFrame] = None) -> np.ndarray:
        if self._model is None:
            return np.zeros(steps, dtype=float)
        window = (context_df if context_df is not None else self._last_window).copy()
        return self._recursive_forecast(window, steps)

    def evaluate_test(self, test_df: pd.DataFrame) -> Dict:
        if self._model is None:
            self.test_metrics = {"mae": float("nan"), "rmse": float("nan"), "wape": float("nan"), "r2": float("nan")}
            return self.test_metrics
        test_clean = test_df[self._feature_cols + [TARGET_COL]].dropna()
        if len(test_clean) == 0:
            self.test_metrics = {"mae": float("nan"), "rmse": float("nan"), "wape": float("nan"), "r2": float("nan")}
            return self.test_metrics
        X_test = test_clean[self._feature_cols].values
        y_test = test_clean[TARGET_COL].values
        y_pred = np.clip(self._model.predict(X_test), 0, None)
        self.test_metrics = compute_metrics(y_test, y_pred, self.name)
        return self.test_metrics

    def _recursive_forecast(self, window: pd.DataFrame, steps: int) -> np.ndarray:
        predictions = []
        for _ in range(steps):
            row = window.tail(1).copy()
            avail = [c for c in self._feature_cols if c in row.columns]
            X = row[avail].values
            try:
                pred = float(np.clip(self._model.predict(X)[0], 0, None))
            except Exception:
                pred = 0.0
            predictions.append(pred)
            new_row = row.copy()
            new_row["lag_1"] = pred
            new_row["total_vehicles"] = pred
            window = pd.concat([window, new_row], ignore_index=True)
        return np.array(predictions, dtype=float)

    def save(self, camera_id: str, junction: str, direction: str) -> str:
        model_id = f"lightgbm_{camera_id}_{junction}_{direction}".replace(" ", "_").lower()
        meta = {
            "model_subtype": "lightgbm",
            "camera_id": camera_id,
            "junction": junction,
            "direction": direction,
            "feature_cols": self._feature_cols,
            "limitation": self.limitation,
            "train_duration_s": self.train_duration_s,
            "train_metrics": self.train_metrics,
            "val_metrics": self.val_metrics,
            "test_metrics": self.test_metrics,
            "supported_horizons": ["15m", "30m", "1h"],
            "trained_at": datetime.now(timezone.utc).isoformat(),
        }
        return model_registry.save_model(self._model, "lightgbm", model_id, meta)
