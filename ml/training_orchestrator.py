"""
TrafficSense AI – Training Orchestrator
========================================
Runs the full training pipeline in a background thread,
tracking status, logging progress, and writing a training report.
"""
from __future__ import annotations

import json
import logging
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from ml.data_prep import ml_data_service, VEHICLE_COLS
from ml.models import BaselineModel, ARIMAModel, XGBoostModel, LightGBMModel, TARGET_COL
from ml.model_registry import model_registry
from ml.metrics import compute_metrics

logger = logging.getLogger("trafficsense.ml.training")

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
ML_DIR = WORKSPACE_ROOT / "ml"
REPORTS_DIR = ML_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Shared training state
_training_lock = threading.Lock()
_training_state: Dict = {
    "status": "idle",           # idle | running | completed | failed
    "started_at": None,
    "completed_at": None,
    "progress_pct": 0,
    "current_step": "",
    "logs": [],
    "error": None,
    "results": None,
}


def get_training_state() -> Dict:
    with _training_lock:
        return dict(_training_state)


def _log(msg: str, level: str = "info"):
    ts = datetime.now(timezone.utc).isoformat()
    entry = {"ts": ts, "level": level, "msg": msg}
    with _training_lock:
        _training_state["logs"].append(entry)
        _training_state["current_step"] = msg
    if level == "error":
        logger.error(msg)
    else:
        logger.info(msg)


def _update_state(**kwargs):
    with _training_lock:
        _training_state.update(kwargs)


def run_training_pipeline(force_regenerate: bool = False) -> bool:
    """
    Entry point called by the API.
    Returns True if started, False if already running.
    """
    with _training_lock:
        if _training_state["status"] == "running":
            return False
        _training_state.update({
            "status": "running",
            "started_at": datetime.now(timezone.utc).isoformat(),
            "completed_at": None,
            "progress_pct": 0,
            "current_step": "Initialising",
            "logs": [],
            "error": None,
            "results": None,
        })

    t = threading.Thread(
        target=_training_pipeline_thread,
        args=(force_regenerate,),
        daemon=True,
    )
    t.start()
    return True


def _training_pipeline_thread(force_regenerate: bool):
    try:
        _execute_pipeline(force_regenerate)
    except Exception as e:
        _log(f"CRITICAL TRAINING ERROR: {e}", "error")
        _update_state(
            status="failed",
            completed_at=datetime.now(timezone.utc).isoformat(),
            error=str(e),
        )


def _execute_pipeline(force_regenerate: bool):
    """Full ordered training pipeline."""

    # ---- Step 1: Load & prepare data ----
    _log("Step 1/8: Loading and preparing ML dataset"); _update_state(progress_pct=5)
    df, meta = ml_data_service.load_and_prepare(force_regenerate=force_regenerate)
    n_real = meta["real_observations"]
    n_syn = meta["synthetic_observations"]
    _log(
        f"Dataset ready: {len(df)} rows ({n_real} real + {n_syn} synthetic). "
        f"Dates: {meta['date_range']['start']} → {meta['date_range']['end']}"
    )

    # ---- Step 2: Identify camera groups ----
    _log("Step 2/8: Identifying camera/junction/direction groups"); _update_state(progress_pct=10)
    groups = df[["camera_id", "junction", "direction"]].drop_duplicates().values.tolist()
    _log(f"Groups found: {len(groups)} → {groups}")

    all_results = []

    for grp_idx, (camera_id, junction, direction) in enumerate(groups):
        _log(f"Step 3/8: Preparing series for {camera_id} / {junction} / {direction}")
        _update_state(progress_pct=15 + grp_idx * 5)

        # Filter to this camera group
        mask = (
            (df["camera_id"] == camera_id)
            & (df["junction"] == junction)
            & (df["direction"] == direction)
        )
        grp_df = df[mask].sort_values("parsed_timestamp").reset_index(drop=True)
        series = grp_df["total_vehicles"].astype(float)

        # Chronological split
        train_df, val_df, test_df = ml_data_service.chronological_split(grp_df)
        train_series = train_df["total_vehicles"].astype(float)
        val_series = val_df["total_vehicles"].astype(float)
        test_series = test_df["total_vehicles"].astype(float)

        _log(
            f"  Split: train={len(train_df)}, val={len(val_df)}, test={len(test_df)} rows. "
            f"  Train period: {train_df['parsed_timestamp'].iloc[0]} → {train_df['parsed_timestamp'].iloc[-1]}"
        )

        grp_results: Dict = {
            "camera_id": camera_id,
            "junction": junction,
            "direction": direction,
            "n_train": len(train_df),
            "n_val": len(val_df),
            "n_test": len(test_df),
            "models": {},
        }

        # ---- Baseline (Persistence) ----
        _log("Step 4/8: Training Baseline (Persistence)"); _update_state(progress_pct=25)
        try:
            b_persist = BaselineModel("persistence").fit(train_series, val_series)
            b_persist.evaluate_test(test_series, train_series)
            mid = b_persist.save(camera_id, junction, direction)
            grp_results["models"]["baseline_persistence"] = {
                "model_id": mid, "train": b_persist.train_metrics,
                "val": b_persist.val_metrics, "test": b_persist.test_metrics,
                "duration_s": b_persist.train_duration_s, "limitation": None,
            }
            _log(f"  Persistence baseline  → test MAE={b_persist.test_metrics.get('mae'):.2f}")
        except Exception as e:
            _log(f"  Baseline persistence failed: {e}", "error")

        # ---- Baseline (Historical Average) ----
        try:
            b_avg = BaselineModel("hist_avg").fit(train_series, val_series)
            b_avg.evaluate_test(test_series, train_series)
            mid = b_avg.save(camera_id, junction, direction)
            grp_results["models"]["baseline_hist_avg"] = {
                "model_id": mid, "train": b_avg.train_metrics,
                "val": b_avg.val_metrics, "test": b_avg.test_metrics,
                "duration_s": b_avg.train_duration_s, "limitation": None,
            }
            _log(f"  HistAvg baseline  → test MAE={b_avg.test_metrics.get('mae'):.2f}")
        except Exception as e:
            _log(f"  Baseline hist_avg failed: {e}", "error")

        # ---- ARIMA ----
        _log("Step 5/8: Training ARIMA"); _update_state(progress_pct=40)
        try:
            arima = ARIMAModel(order=(1, 0, 1)).fit(train_series, val_series)
            arima.evaluate_test(test_series, train_series)
            mid = arima.save(camera_id, junction, direction)
            grp_results["models"]["arima"] = {
                "model_id": mid, "train": arima.train_metrics,
                "val": arima.val_metrics, "test": arima.test_metrics,
                "duration_s": arima.train_duration_s, "limitation": arima.limitation,
            }
            _log(f"  ARIMA → test MAE={arima.test_metrics.get('mae')}")
        except Exception as e:
            _log(f"  ARIMA failed: {e}", "error")

        # ---- XGBoost ----
        _log("Step 6/8: Training XGBoost"); _update_state(progress_pct=60)
        try:
            xgb_model = XGBoostModel().fit(train_df, val_df)
            xgb_model.evaluate_test(test_df)
            mid = xgb_model.save(camera_id, junction, direction)
            grp_results["models"]["xgboost"] = {
                "model_id": mid, "train": xgb_model.train_metrics,
                "val": xgb_model.val_metrics, "test": xgb_model.test_metrics,
                "duration_s": xgb_model.train_duration_s, "limitation": xgb_model.limitation,
            }
            _log(f"  XGBoost → test MAE={xgb_model.test_metrics.get('mae')}")
        except Exception as e:
            _log(f"  XGBoost failed: {e}", "error")

        # ---- LightGBM ----
        _log("Step 7/8: Training LightGBM"); _update_state(progress_pct=78)
        try:
            lgb_model = LightGBMModel().fit(train_df, val_df)
            lgb_model.evaluate_test(test_df)
            mid = lgb_model.save(camera_id, junction, direction)
            grp_results["models"]["lightgbm"] = {
                "model_id": mid, "train": lgb_model.train_metrics,
                "val": lgb_model.val_metrics, "test": lgb_model.test_metrics,
                "duration_s": lgb_model.train_duration_s, "limitation": lgb_model.limitation,
            }
            _log(f"  LightGBM → test MAE={lgb_model.test_metrics.get('mae')}")
        except Exception as e:
            _log(f"  LightGBM failed: {e}", "error")

        # ---- Comparison: select best ----
        _log("Step 8/8: Selecting best model"); _update_state(progress_pct=90)
        candidates = {
            name: d["test"]["mae"]
            for name, d in grp_results["models"].items()
            if isinstance(d.get("test", {}).get("mae"), float)
        }
        if candidates:
            best_name = min(candidates, key=candidates.get)
            best_mae = candidates[best_name]
            grp_results["best_model"] = best_name
            grp_results["best_mae"] = best_mae
            _log(f"  Best model: {best_name} (test MAE={best_mae:.2f})")
        else:
            grp_results["best_model"] = None
            grp_results["best_mae"] = None

        all_results.append(grp_results)

    # ---- Write report ----
    report = {
        "pipeline_run_at": datetime.now(timezone.utc).isoformat(),
        "data_strategy": meta.get("data_strategy"),
        "total_rows": meta.get("total_rows"),
        "real_observations": meta.get("real_observations"),
        "synthetic_observations": meta.get("synthetic_observations"),
        "results": all_results,
    }
    report_path = REPORTS_DIR / "training_report.json"
    report_path.write_text(json.dumps(report, indent=2, default=str))

    _update_state(
        status="completed",
        completed_at=datetime.now(timezone.utc).isoformat(),
        progress_pct=100,
        results=report,
    )
    _log("Training pipeline completed successfully.")
