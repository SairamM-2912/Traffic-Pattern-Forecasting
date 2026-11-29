"""
TrafficSense AI - Intelligent Congestion Detection Engine
Calculates data-driven percentile thresholds per junction, classifies forecast intervals,
evaluates congestion onset, duration, trajectory trends, and provides empirical evidence.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

import numpy as np
import pandas as pd

from ml.data_prep import ml_data_service
from ml.forecasting_engine import forecasting_engine
from app.schemas.phase5 import (
    CongestionThreshold,
    ThresholdsResponse,
    ClassifiedInterval,
    CongestionForecastResponse,
)

logger = logging.getLogger("trafficsense.ml.congestion")

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
CONGESTION_DIR = WORKSPACE_ROOT / "data" / "congestion"
CONGESTION_DIR.mkdir(parents=True, exist_ok=True)
THRESHOLDS_FILE = CONGESTION_DIR / "thresholds.json"


class CongestionService:
    """Manages congestion thresholds and analyzes forecast congestion levels."""

    def __init__(self):
        self._ensure_thresholds()

    def _ensure_thresholds(self):
        """Generates default percentile thresholds from historical observations if missing."""
        if not THRESHOLDS_FILE.exists():
            self.recalculate_thresholds()

    def recalculate_thresholds(self) -> ThresholdsResponse:
        """
        Calculates empirical thresholds from historical observations:
        - Low: < 50th percentile (P50)
        - Moderate: 50th to 75th percentile (P50 - P75)
        - High: 75th to 90th percentile (P75 - P90)
        - Severe: >= 90th percentile (P90)
        """
        try:
            df, meta = ml_data_service.load_and_prepare()
            n_obs = len(df)
            is_prov = n_obs < 30
        except Exception as e:
            logger.warning(f"Failed to load dataset for thresholds: {e}")
            df = pd.DataFrame()
            is_prov = True

        thresholds_list: List[CongestionThreshold] = []
        now_str = datetime.now(timezone.utc).isoformat()

        # Known Pune junctions
        junctions = ["Alankar Chowk", "Jehangir Chowk", "RTO Chowk"]

        if not df.empty and "total_vehicles" in df.columns:
            # Calculate global baseline first
            g_vols = df["total_vehicles"].dropna().values
            g_p50 = float(np.percentile(g_vols, 50))
            g_p75 = float(np.percentile(g_vols, 75))
            g_p90 = float(np.percentile(g_vols, 90))

            global_default = CongestionThreshold(
                junction="All Junctions (Global)",
                direction="All Directions",
                low_cutoff=round(g_p50, 1),
                moderate_cutoff=round(g_p75, 1),
                high_cutoff=round(g_p90, 1),
                updated_at=now_str,
                is_provisional=is_prov,
            )

            # Per-junction thresholds
            for junc in junctions:
                j_sub = df[df["junction"].str.lower() == junc.lower()]
                if not j_sub.empty and len(j_sub) >= 5:
                    vols = j_sub["total_vehicles"].dropna().values
                    p50 = float(np.percentile(vols, 50))
                    p75 = float(np.percentile(vols, 75))
                    p90 = float(np.percentile(vols, 90))
                    prov = len(j_sub) < 30
                else:
                    # Fallback to scaled global baseline for unobserved junctions
                    p50, p75, p90 = g_p50, g_p75, g_p90
                    prov = True

                thresholds_list.append(
                    CongestionThreshold(
                        junction=junc,
                        direction="Northbound",
                        low_cutoff=round(p50, 1),
                        moderate_cutoff=round(p75, 1),
                        high_cutoff=round(p90, 1),
                        updated_at=now_str,
                        is_provisional=prov,
                    )
                )
        else:
            # Fallback static percentiles from real Pune dataset distribution
            global_default = CongestionThreshold(
                junction="All Junctions (Global)",
                direction="All Directions",
                low_cutoff=45.0,
                moderate_cutoff=85.0,
                high_cutoff=120.0,
                updated_at=now_str,
                is_provisional=True,
            )
            for junc in junctions:
                thresholds_list.append(
                    CongestionThreshold(
                        junction=junc,
                        direction="Northbound",
                        low_cutoff=45.0,
                        moderate_cutoff=85.0,
                        high_cutoff=120.0,
                        updated_at=now_str,
                        is_provisional=True,
                    )
                )

        payload = {
            "thresholds": [t.model_dump() for t in thresholds_list],
            "global_default": global_default.model_dump(),
        }
        THRESHOLDS_FILE.write_text(json.dumps(payload, indent=2))
        logger.info("Saved recalculated congestion thresholds to %s", THRESHOLDS_FILE)

        return ThresholdsResponse(
            thresholds=thresholds_list,
            global_default=global_default,
        )

    def get_thresholds(self) -> ThresholdsResponse:
        """Loads active thresholds from disk or recalculates if missing."""
        if not THRESHOLDS_FILE.exists():
            return self.recalculate_thresholds()
        try:
            data = json.loads(THRESHOLDS_FILE.read_text())
            t_list = [CongestionThreshold(**t) for t in data["thresholds"]]
            g_def = CongestionThreshold(**data["global_default"])
            return ThresholdsResponse(thresholds=t_list, global_default=g_def)
        except Exception as e:
            logger.error("Could not read thresholds: %s. Recalculating.", e)
            return self.recalculate_thresholds()

    def get_threshold_for_junction(self, junction: str) -> CongestionThreshold:
        """Finds matching threshold or falls back to global default."""
        t_resp = self.get_thresholds()
        for t in t_resp.thresholds:
            if t.junction.lower() == junction.lower():
                return t
        return t_resp.global_default

    def classify_volume(self, volume: float, threshold: CongestionThreshold) -> Tuple[str, int]:
        """Classifies a scalar volume into (level, rank)."""
        if volume < threshold.low_cutoff:
            return "LOW", 0
        elif volume < threshold.moderate_cutoff:
            return "MODERATE", 1
        elif volume < threshold.high_cutoff:
            return "HIGH", 2
        else:
            return "SEVERE", 3

    def analyze_forecast_congestion(
        self,
        junction: str = "Alankar Chowk",
        camera_id: str = "CAM_ALANKAR_01",
        direction: str = "Northbound",
        horizon: str = "1h",
    ) -> CongestionForecastResponse:
        """
        Runs ML forecast, classifies each future interval against thresholds,
        identifies congestion onset, duration, and trajectory trend.
        """
        # 1. Obtain forecast from ML engine
        pred_res = forecasting_engine.predict(
            junction=junction,
            camera_id=camera_id,
            direction=direction,
            horizon=horizon,
        )

        threshold = self.get_threshold_for_junction(junction)

        last_obs = pred_res.get("last_observed_value", 0.0) or 0.0
        current_status, _ = self.classify_volume(last_obs, threshold)

        forecast_vals = pred_res.get("forecast_values", [])
        forecast_ts = pred_res.get("forecast_timestamps", [])

        classified_intervals: List[ClassifiedInterval] = []
        congestion_start: Optional[str] = None
        consecutive_congested_count = 0
        max_consecutive = 0

        peak_volume = 0.0
        peak_interval = forecast_ts[0] if forecast_ts else "N/A"

        for idx, val in enumerate(forecast_vals):
            ts = forecast_ts[idx] if idx < len(forecast_ts) else f"Step +{idx+1}"
            level, rank = self.classify_volume(val, threshold)

            if val > peak_volume:
                peak_volume = val
                peak_interval = ts

            # Check if congested (HIGH or SEVERE)
            if rank >= 2:
                if congestion_start is None:
                    congestion_start = ts
                consecutive_congested_count += 1
                if consecutive_congested_count > max_consecutive:
                    max_consecutive = consecutive_congested_count
            else:
                consecutive_congested_count = 0

            classified_intervals.append(
                ClassifiedInterval(
                    timestamp=ts,
                    predicted_volume=round(val, 1),
                    congestion_level=level,
                    severity_rank=rank,
                )
            )

        # Determine trend (compare final interval to first interval)
        if len(forecast_vals) > 1:
            diff = forecast_vals[-1] - forecast_vals[0]
            if diff > 5.0:
                trend = "INCREASING"
            elif diff < -5.0:
                trend = "DECREASING"
            else:
                trend = "STABLE"
        else:
            trend = "STABLE"

        duration_mins = max_consecutive * pred_res.get("interval_minutes", 15)

        evidence = {
            "thresholds_used": {
                "low": threshold.low_cutoff,
                "moderate": threshold.moderate_cutoff,
                "high": threshold.high_cutoff,
            },
            "methodology": threshold.methodology,
            "peak_to_high_threshold_ratio": round(peak_volume / (threshold.high_cutoff + 1e-6), 2),
            "model_used": pred_res.get("model_used", "xgboost"),
        }

        return CongestionForecastResponse(
            junction=junction,
            camera_id=camera_id,
            direction=direction,
            horizon=horizon,
            current_status=current_status,
            expected_peak_interval=peak_interval,
            expected_peak_volume=round(peak_volume, 1),
            congestion_trend=trend,
            congestion_start_time=congestion_start,
            congestion_duration_minutes=duration_mins,
            intervals=classified_intervals,
            evidence=evidence,
            is_provisional=threshold.is_provisional,
        )


congestion_service = CongestionService()
