"""
TrafficSense AI – ML Evaluation Metrics
========================================
Shared metric functions used across all model classes.
Avoids MAPE on zero-containing traffic counts; uses WAPE instead.
"""
from __future__ import annotations
import math
from typing import Dict, Tuple
import numpy as np


def compute_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    model_name: str = "",
) -> Dict[str, float]:
    """
    Compute MAE, RMSE, WAPE, R² for a set of predictions.

    - WAPE  = sum(|actual - pred|) / sum(|actual|)  – handles zeros safely.
    - MAPE  is NOT computed due to zero-count risk in traffic data.
    - R²    is included as a supplementary metric only; can be negative.
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    # Clip predictions to non-negative (vehicle counts cannot be negative)
    y_pred = np.clip(y_pred, 0, None)

    n = len(y_true)
    if n == 0:
        return {"mae": float("nan"), "rmse": float("nan"), "wape": float("nan"), "r2": float("nan")}

    mae = float(np.mean(np.abs(y_true - y_pred)))
    rmse = float(math.sqrt(np.mean((y_true - y_pred) ** 2)))

    denom = float(np.sum(np.abs(y_true)))
    wape = float(np.sum(np.abs(y_true - y_pred)) / denom) if denom > 0 else float("nan")

    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")

    return {"mae": round(mae, 4), "rmse": round(rmse, 4), "wape": round(wape, 4), "r2": round(r2, 4)}
