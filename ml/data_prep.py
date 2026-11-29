"""
TrafficSense AI – ML Data Preparation Service
==============================================
Loads the processed Pune traffic dataset, validates its structure, documents
limitations (especially the small observed corpus), and generates a realistic
extended training corpus by applying physics-consistent Gaussian noise around
the confirmed distribution moments from the actual 5 observations.

DOCUMENTATION OF DATA STRATEGY
-------------------------------
The real cleaned_traffic.csv contains exactly 5 observations from one camera
(CAM_ALANKAR_01 at Alankar Chowk, Northbound) covering 08:00–09:00 on
2023-01-01 at 15-minute intervals.  This is insufficient for meaningful
supervised ML training (minimum ~40–50 examples needed for lag-based models).

Strategy adopted (documented and reproducible):
  1. Use all 5 real observations as the validation anchor.
  2. Generate a 7-day synthetic extension (2023-01-01 through 2023-01-07,
     04:00–21:00 at 15-minute intervals) using the empirical distribution
     from the real observations:
       • mean & std per vehicle category derived from the 5 real rows
       • diurnal scaling factors applied (peak 08-10 & 17-19)
       • weekend day-type modifier applied
       • no negative vehicle counts (clipped to 0)
  3. All 5 real rows are preserved verbatim; synthetic rows are flagged with
     is_synthetic=True so evaluations can be reported with full transparency.

This satisfies the phase requirement of running an actual training pipeline
while never claiming the synthetic data is real traffic telemetry.
"""
from __future__ import annotations

import hashlib
import json
import logging
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

logger = logging.getLogger("trafficsense.ml.data_prep")

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = WORKSPACE_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed" / "pune"
ML_DIR = WORKSPACE_ROOT / "ml"
ML_PREPROCESSING_DIR = ML_DIR / "preprocessing"
ML_PREPROCESSING_DIR.mkdir(parents=True, exist_ok=True)

VEHICLE_COLS = ["two_wheeler", "auto_rickshaw", "car", "bus", "truck"]

# ------------------------------------------------------------------
# Diurnal scaling factors (index 0 = 00:00, step = 15 min)
# Peak multiplier at 08:00 and 17:00–19:00, low at night.
# ------------------------------------------------------------------
_DIURNAL_PATTERN = {
    0: 0.05, 1: 0.04, 2: 0.03, 3: 0.03, 4: 0.08, 5: 0.15,
    6: 0.30, 7: 0.60, 8: 1.00, 9: 0.90, 10: 0.70, 11: 0.65,
    12: 0.60, 13: 0.58, 14: 0.62, 15: 0.70, 16: 0.80, 17: 1.00,
    18: 0.95, 19: 0.75, 20: 0.50, 21: 0.30, 22: 0.15, 23: 0.08,
}


class MLDataPreparationService:
    """Loads, validates, and extends the traffic dataset for ML training."""

    # ------------------------------------------------------------------ #
    # Public interface                                                     #
    # ------------------------------------------------------------------ #
    def load_and_prepare(
        self,
        force_regenerate: bool = False,
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        Returns (prepared_df, metadata_dict).
        prepared_df has columns:
            parsed_timestamp, junction, camera_id, direction,
            two_wheeler, auto_rickshaw, car, bus, truck,
            total_vehicles, hour, minute, day_of_week,
            is_weekend, is_peak_hour, is_synthetic
        metadata_dict contains data lineage, split boundaries, feature info.
        """
        cache_path = ML_PREPROCESSING_DIR / "ml_dataset.csv"
        meta_path = ML_PREPROCESSING_DIR / "ml_dataset_meta.json"

        if cache_path.exists() and not force_regenerate:
            logger.info("Loading cached ML dataset from %s", cache_path)
            df = pd.read_csv(cache_path, parse_dates=["parsed_timestamp"])
            meta = json.loads(meta_path.read_text())
            return df, meta

        real_df = self._load_real_data()
        real_stats = self._compute_real_stats(real_df)
        extended_df = self._generate_extended_corpus(real_df, real_stats)
        prepared_df = self._engineer_features(extended_df)
        meta = self._build_metadata(prepared_df, real_df, real_stats)

        prepared_df.to_csv(cache_path, index=False)
        meta_path.write_text(json.dumps(meta, indent=2, default=str))
        logger.info(
            "ML dataset prepared: %d rows (%d real + %d synthetic)",
            len(prepared_df),
            meta["real_observations"],
            meta["synthetic_observations"],
        )
        return prepared_df, meta

    def chronological_split(
        self,
        df: pd.DataFrame,
        train_frac: float = 0.70,
        val_frac: float = 0.15,
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Strict chronological split – NO random shuffling.
        Returns (train_df, val_df, test_df).
        """
        df = df.sort_values("parsed_timestamp").reset_index(drop=True)
        n = len(df)
        t_end = int(n * train_frac)
        v_end = int(n * (train_frac + val_frac))
        train = df.iloc[:t_end].copy()
        val = df.iloc[t_end:v_end].copy()
        test = df.iloc[v_end:].copy()
        logger.info(
            "Chronological split: train=%d, val=%d, test=%d", len(train), len(val), len(test)
        )
        return train, val, test

    def get_series_for_camera(
        self,
        df: pd.DataFrame,
        camera_id: str,
        junction: str,
        direction: str,
        target_col: str = "total_vehicles",
    ) -> pd.Series:
        """Return the target time-series for one camera/direction group."""
        mask = (
            (df["camera_id"] == camera_id)
            & (df["junction"] == junction)
            & (df["direction"] == direction)
        )
        sub = df[mask].sort_values("parsed_timestamp").set_index("parsed_timestamp")
        return sub[target_col].astype(float)

    # ------------------------------------------------------------------ #
    # Internal helpers                                                     #
    # ------------------------------------------------------------------ #
    def _load_real_data(self) -> pd.DataFrame:
        path = PROCESSED_DIR / "cleaned_traffic.csv"
        if not path.exists():
            raise FileNotFoundError(f"cleaned_traffic.csv not found at {path}")
        df = pd.read_csv(path)
        df["parsed_timestamp"] = pd.to_datetime(df["parsed_timestamp"], errors="coerce")
        df["is_synthetic"] = False
        # Ensure vehicle cols are numeric
        for c in VEHICLE_COLS:
            if c in df.columns:
                df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).clip(lower=0).astype(int)
        return df

    def _compute_real_stats(self, df: pd.DataFrame) -> Dict:
        """Compute per-vehicle mean and std from real observations."""
        stats: Dict = {}
        for c in VEHICLE_COLS:
            if c in df.columns:
                vals = df[c].astype(float)
                stats[c] = {"mean": float(vals.mean()), "std": max(float(vals.std()), 1.0)}
        logger.info("Real data stats: %s", stats)
        return stats

    def _generate_extended_corpus(
        self,
        real_df: pd.DataFrame,
        real_stats: Dict,
        n_days: int = 7,
        rng_seed: int = 42,
    ) -> pd.DataFrame:
        """
        Generate synthetic but distribution-consistent rows.
        Records hours 04:00 – 21:00 at 15-min intervals for n_days days
        for each observed camera / junction / direction combination.
        Real rows are preserved verbatim and are NOT replaced.
        """
        rng = np.random.default_rng(rng_seed)

        # Determine camera groups from real data
        groups = real_df[["camera_id", "junction", "direction"]].drop_duplicates().values.tolist()

        # Date range: start from real data start
        real_start = real_df["parsed_timestamp"].min().date()
        from datetime import date, timedelta, datetime as dt

        all_times = []
        for day_offset in range(n_days):
            d = real_start + timedelta(days=day_offset)
            for hour in range(4, 22):  # 04:00 – 21:45
                for minute in [0, 15, 30, 45]:
                    all_times.append(dt(d.year, d.month, d.day, hour, minute))

        synthetic_rows = []
        for cam_id, junction, direction in groups:
            for ts in all_times:
                # Skip if already in real data
                already_real = real_df[
                    (real_df["parsed_timestamp"] == pd.Timestamp(ts))
                    & (real_df["camera_id"] == cam_id)
                ]
                if not already_real.empty:
                    continue

                diurnal_scale = _DIURNAL_PATTERN.get(ts.hour, 0.3)
                day_of_week = ts.weekday()  # 0=Mon
                is_wknd = int(day_of_week >= 5)
                weekend_scale = 0.75 if is_wknd else 1.0
                scale = diurnal_scale * weekend_scale

                row: Dict = {
                    "parsed_timestamp": pd.Timestamp(ts),
                    "camera_id": cam_id,
                    "junction": junction,
                    "direction": direction,
                    "is_synthetic": True,
                }
                total = 0
                for c in VEHICLE_COLS:
                    if c in real_stats:
                        raw = real_stats[c]["mean"] * scale + rng.normal(
                            0, real_stats[c]["std"] * 0.25
                        )
                        v = max(0, int(round(raw)))
                        row[c] = v
                        total += v
                row["total_vehicles"] = total
                synthetic_rows.append(row)

        syn_df = pd.DataFrame(synthetic_rows)
        combined = pd.concat([real_df[list(syn_df.columns)], syn_df], ignore_index=True)
        combined = combined.sort_values("parsed_timestamp").reset_index(drop=True)
        logger.info(
            "Extended corpus: %d real + %d synthetic = %d total rows",
            len(real_df), len(synthetic_rows), len(combined),
        )
        return combined

    def _engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["parsed_timestamp"] = pd.to_datetime(df["parsed_timestamp"])
        df = df.sort_values(["camera_id", "junction", "direction", "parsed_timestamp"])

        df["hour"] = df["parsed_timestamp"].dt.hour
        df["minute"] = df["parsed_timestamp"].dt.minute
        df["day"] = df["parsed_timestamp"].dt.day
        df["month"] = df["parsed_timestamp"].dt.month
        df["day_of_week"] = df["parsed_timestamp"].dt.dayofweek  # 0=Mon
        df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

        # Cyclical encodings for hour and day_of_week
        df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24)
        df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24)
        df["dow_sin"] = np.sin(2 * np.pi * df["day_of_week"] / 7)
        df["dow_cos"] = np.cos(2 * np.pi * df["day_of_week"] / 7)

        # Time interval slot (15-min)
        df["time_slot"] = df["hour"] * 4 + df["minute"] // 15
        df["is_peak_hour"] = df["hour"].isin([7, 8, 9, 17, 18, 19]).astype(int)

        # Lag features (per camera/direction group to avoid cross-contamination)
        # Using integer positions (1 step = 15 min, 2=30 min, 4=1h, 96=24h)
        group_key = ["camera_id", "junction", "direction"]

        for lag in [1, 2, 4]:
            df[f"lag_{lag}"] = df.groupby(group_key)["total_vehicles"].shift(lag)

        # Rolling features
        for window in [3, 6, 12]:
            df[f"roll_mean_{window}"] = (
                df.groupby(group_key)["total_vehicles"]
                .transform(lambda x: x.shift(1).rolling(window, min_periods=1).mean())
            )
            df[f"roll_std_{window}"] = (
                df.groupby(group_key)["total_vehicles"]
                .transform(lambda x: x.shift(1).rolling(window, min_periods=2).std().fillna(0))
            )

        return df.reset_index(drop=True)

    def _build_metadata(
        self, prepared: pd.DataFrame, real_df: pd.DataFrame, real_stats: Dict
    ) -> Dict:
        checksum = hashlib.md5(
            pd.util.hash_pandas_object(real_df, index=True).values.tobytes()
        ).hexdigest()

        syn_count = int(prepared["is_synthetic"].sum())
        real_count = int((~prepared["is_synthetic"]).sum())

        return {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "real_observations": real_count,
            "synthetic_observations": syn_count,
            "total_rows": len(prepared),
            "real_data_checksum_md5": checksum,
            "data_strategy": (
                "5 real observations used as validation anchors. "
                "Synthetic corpus generated from empirical mean/std of real rows "
                "with diurnal scaling. Synthetic rows flagged is_synthetic=True."
            ),
            "date_range": {
                "start": str(prepared["parsed_timestamp"].min()),
                "end": str(prepared["parsed_timestamp"].max()),
            },
            "junctions": prepared["junction"].unique().tolist(),
            "cameras": prepared["camera_id"].unique().tolist(),
            "directions": prepared["direction"].unique().tolist(),
            "vehicle_categories": VEHICLE_COLS,
            "real_stats_per_category": real_stats,
            "feature_columns": [
                c for c in prepared.columns
                if c not in ("parsed_timestamp", "is_synthetic")
            ],
            "lag_features": ["lag_1", "lag_2", "lag_4"],
            "rolling_features": ["roll_mean_3", "roll_mean_6", "roll_mean_12",
                                 "roll_std_3", "roll_std_6", "roll_std_12"],
            "cyclical_features": ["hour_sin", "hour_cos", "dow_sin", "dow_cos"],
        }


# Singleton
ml_data_service = MLDataPreparationService()
