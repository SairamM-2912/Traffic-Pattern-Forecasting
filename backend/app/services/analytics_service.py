"""
TrafficSense AI - Exploratory Data Analysis (EDA) Service
Provides advanced statistical and pattern analytics on processed heterogeneous traffic datasets.
Strictly derives metrics from observed data without fabricating records or treating missing buckets as zero.
"""
import io
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Any

import pandas as pd
import numpy as np

from app.schemas.analytics import (
    AnalyticsFilterParams,
    AnalyticsOverviewResponse,
    PeakObservationRecord,
    HourlyAnalysisResponse,
    HourlyDataPoint,
    DailyAnalysisResponse,
    DailyDataPoint,
    JunctionAnalysisResponse,
    JunctionItem,
    VehicleAnalysisResponse,
    VehicleCategoryItem,
    HeatmapResponse,
    HeatmapCell,
    DirectionAnalysisResponse,
    DirectionItem,
    StatisticalAnalysisResponse,
    DescriptiveMetric,
    InsightsResponse,
    InsightItem,
)

logger = logging.getLogger("trafficsense.analytics")

# Base directory paths
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DATA_DIR = WORKSPACE_ROOT / "data"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Known reference Pune junctions for coverage auditing
KNOWN_PUNE_JUNCTIONS = ["Alankar Chowk", "Jehangir Chowk", "RTO Chowk"]

METADATA_COLUMNS = {
    "timestamp",
    "camera_id",
    "junction",
    "direction",
    "parsed_timestamp",
    "date",
    "year",
    "month",
    "day",
    "day_of_week",
    "day_name",
    "is_weekend",
    "hour",
    "minute",
    "time_interval_slot",
    "is_peak_hour",
    "total_vehicles",
    "_source_file",
}


class AnalyticsServiceError(Exception):
    """Exception raised for errors in analytics service."""
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class AnalyticsService:
    """Computes EDA metrics, summaries, distributions, and insights."""

    def resolve_dataset_file(self, dataset_id: Optional[str] = "pune-traffic") -> Tuple[Path, str]:
        """Locates the cleaned_traffic.csv for the given dataset ID."""
        cleaned_id = dataset_id.strip() if dataset_id else "pune-traffic"
        
        # Check standard Pune path
        if cleaned_id in ("pune", "pune-traffic"):
            pune_path = PROCESSED_DATA_DIR / "pune" / "cleaned_traffic.csv"
            if pune_path.exists():
                return pune_path, "pune-traffic"
            raise AnalyticsServiceError(
                "Processed Pune dataset not found at data/processed/pune/cleaned_traffic.csv. "
                "Please process the dataset first.",
                status_code=404,
            )
        
        # Check direct dataset_id path
        target_path = PROCESSED_DATA_DIR / cleaned_id / "cleaned_traffic.csv"
        if target_path.exists():
            return target_path, cleaned_id

        # If a specific ID was passed and not found, do not fall back
        raise AnalyticsServiceError(
            f"No processed traffic dataset found for identifier '{cleaned_id}'. "
            "Please ensure data has been uploaded and processed through the Dataset Management module.",
            status_code=404,
        )

    def load_cleaned_data(self, dataset_id: Optional[str] = "pune-traffic") -> Tuple[pd.DataFrame, str]:
        """Loads and normalizes the cleaned dataset into a Pandas DataFrame."""
        file_path, actual_id = self.resolve_dataset_file(dataset_id)
        try:
            df = pd.read_csv(file_path)
        except Exception as e:
            logger.error(f"Failed to read cleaned data from {file_path}: {e}")
            raise AnalyticsServiceError(f"Could not read dataset file: {str(e)}", status_code=500)

        if df.empty:
            raise AnalyticsServiceError("Dataset contains 0 observation records.", status_code=422)

        # Ensure derived temporal columns exist if not present
        if "parsed_timestamp" in df.columns:
            df["parsed_timestamp"] = pd.to_datetime(df["parsed_timestamp"], errors="coerce")
        elif "timestamp" in df.columns:
            df["parsed_timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        else:
            df["parsed_timestamp"] = pd.date_range("2023-01-01", periods=len(df), freq="15min")

        if "date" not in df.columns:
            df["date"] = df["parsed_timestamp"].dt.strftime("%Y-%m-%d")
        if "hour" not in df.columns:
            df["hour"] = df["parsed_timestamp"].dt.hour
        if "minute" not in df.columns:
            df["minute"] = df["parsed_timestamp"].dt.minute
        if "day_name" not in df.columns:
            df["day_name"] = df["parsed_timestamp"].dt.day_name()
        if "is_weekend" not in df.columns:
            df["is_weekend"] = df["parsed_timestamp"].dt.dayofweek.isin([5, 6]).astype(int)

        # Standardize strings
        for str_col in ["junction", "camera_id", "direction"]:
            if str_col in df.columns:
                df[str_col] = df[str_col].astype(str).str.strip()

        return df, actual_id

    def detect_vehicle_categories(self, df: pd.DataFrame) -> List[str]:
        """Identifies columns representing vehicle category volume counts."""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        v_cols = [c for c in numeric_cols if c not in METADATA_COLUMNS]
        # Standard preferred order if present
        ordered_known = ["two_wheeler", "auto_rickshaw", "car", "bus", "truck"]
        sorted_cols = [c for c in ordered_known if c in v_cols]
        for c in v_cols:
            if c not in sorted_cols:
                sorted_cols.append(c)
        return sorted_cols

    def filter_dataframe(self, df: pd.DataFrame, filters: AnalyticsFilterParams) -> pd.DataFrame:
        """Applies query filters cleanly to the DataFrame."""
        filtered = df.copy()

        if filters.junction and filters.junction.strip():
            junc_val = filters.junction.strip().lower()
            if "junction" in filtered.columns:
                filtered = filtered[filtered["junction"].str.lower() == junc_val]

        if filters.camera_id and filters.camera_id.strip():
            cam_val = filters.camera_id.strip().lower()
            if "camera_id" in filtered.columns:
                filtered = filtered[filtered["camera_id"].str.lower() == cam_val]

        if filters.direction and filters.direction.strip():
            dir_val = filters.direction.strip().lower()
            if "direction" in filtered.columns:
                filtered = filtered[filtered["direction"].str.lower() == dir_val]

        if filters.start_date and filters.start_date.strip():
            filtered = filtered[filtered["date"] >= filters.start_date.strip()]

        if filters.end_date and filters.end_date.strip():
            filtered = filtered[filtered["date"] <= filters.end_date.strip()]

        return filtered

    def get_effective_volume_series(
        self, df: pd.DataFrame, vehicle_cols: List[str], vehicle_category: Optional[str] = None
    ) -> pd.Series:
        """Returns the volume series based on whether a specific vehicle category is selected."""
        if vehicle_category and vehicle_category.strip() in vehicle_cols:
            return df[vehicle_category.strip()]
        if "total_vehicles" in df.columns:
            return df["total_vehicles"]
        if vehicle_cols:
            return df[vehicle_cols].sum(axis=1)
        return pd.Series(0, index=df.index)

    # =========================================================================
    # 1. OVERVIEW
    # =========================================================================
    def get_overview(self, filters: AnalyticsFilterParams) -> AnalyticsOverviewResponse:
        df, actual_id = self.load_cleaned_data(filters.dataset_id)
        vehicle_cols = self.detect_vehicle_categories(df)

        # Available options for UI filters before subsetting
        avail_junctions = sorted(df["junction"].dropna().unique().tolist()) if "junction" in df.columns else []
        avail_cameras = sorted(df["camera_id"].dropna().unique().tolist()) if "camera_id" in df.columns else []
        avail_directions = sorted(df["direction"].dropna().unique().tolist()) if "direction" in df.columns else []
        avail_dates = sorted(df["date"].dropna().unique().tolist()) if "date" in df.columns else []

        # Apply filters
        f_df = self.filter_dataframe(df, filters)
        total_records = len(f_df)

        if total_records == 0:
            return AnalyticsOverviewResponse(
                dataset_id=actual_id,
                total_records=0,
                total_vehicles=0,
                start_date=None,
                end_date=None,
                total_days=0,
                junctions_count=0,
                cameras_count=0,
                directions_count=0,
                vehicle_categories=vehicle_cols,
                busiest_junction=None,
                busiest_hour=None,
                dominant_vehicle_category=None,
                dominant_vehicle_percentage=None,
                peak_observation=None,
                coverage_summary="No observations match the selected filter criteria.",
                available_junctions=avail_junctions,
                available_cameras=avail_cameras,
                available_directions=avail_directions,
                available_dates=avail_dates,
            )

        vol_series = self.get_effective_volume_series(f_df, vehicle_cols, filters.vehicle_category)
        total_vehicles = int(vol_series.sum())

        dates = sorted(f_df["date"].dropna().unique().tolist())
        start_date = dates[0] if dates else None
        end_date = dates[-1] if dates else None
        total_days = len(dates)

        junctions_count = int(f_df["junction"].nunique()) if "junction" in f_df.columns else 0
        cameras_count = int(f_df["camera_id"].nunique()) if "camera_id" in f_df.columns else 0
        directions_count = int(f_df["direction"].nunique()) if "direction" in f_df.columns else 0

        # Busiest junction
        busiest_junction = None
        if "junction" in f_df.columns and not f_df.empty:
            junc_sums = f_df.groupby("junction")[vol_series.name].sum() if vol_series.name in f_df.columns else f_df.groupby("junction").apply(lambda g: vol_series.loc[g.index].sum())
            if not junc_sums.empty:
                busiest_junction = str(junc_sums.idxmax())

        # Busiest hour
        busiest_hour = None
        if "hour" in f_df.columns and not f_df.empty:
            hr_sums = f_df.groupby("hour").apply(lambda g: vol_series.loc[g.index].sum())
            if not hr_sums.empty:
                busiest_hour = int(hr_sums.idxmax())

        # Dominant vehicle category
        dominant_cat = None
        dominant_pct = None
        if vehicle_cols and not f_df.empty:
            cat_totals = {c: float(f_df[c].sum()) for c in vehicle_cols if c in f_df.columns}
            all_cat_sum = sum(cat_totals.values())
            if all_cat_sum > 0:
                top_cat = max(cat_totals, key=cat_totals.get)
                dominant_cat = top_cat.replace("_", " ").title()
                dominant_pct = round((cat_totals[top_cat] / all_cat_sum) * 100, 2)

        # Peak observation record
        peak_obs = None
        if not f_df.empty:
            peak_idx = vol_series.idxmax()
            peak_row = f_df.loc[peak_idx]
            peak_obs = PeakObservationRecord(
                timestamp=str(peak_row.get("parsed_timestamp", peak_row.get("timestamp", ""))),
                junction=str(peak_row.get("junction", "Unknown")),
                camera_id=str(peak_row.get("camera_id", "Unknown")),
                direction=str(peak_row.get("direction", "Unknown")),
                total_vehicles=int(vol_series.loc[peak_idx]),
            )

        coverage_summary = (
            f"Observed {total_records} intervals across {total_days} date(s), "
            f"{junctions_count} junction(s), and {cameras_count} camera(s)."
        )

        return AnalyticsOverviewResponse(
            dataset_id=actual_id,
            total_records=total_records,
            total_vehicles=total_vehicles,
            start_date=start_date,
            end_date=end_date,
            total_days=total_days,
            junctions_count=junctions_count,
            cameras_count=cameras_count,
            directions_count=directions_count,
            vehicle_categories=vehicle_cols,
            busiest_junction=busiest_junction,
            busiest_hour=busiest_hour,
            dominant_vehicle_category=dominant_cat,
            dominant_vehicle_percentage=dominant_pct,
            peak_observation=peak_obs,
            coverage_summary=coverage_summary,
            available_junctions=avail_junctions,
            available_cameras=avail_cameras,
            available_directions=avail_directions,
            available_dates=avail_dates,
        )

    # =========================================================================
    # 2. HOURLY TRAFFIC ANALYSIS
    # =========================================================================
    def get_hourly_analysis(self, filters: AnalyticsFilterParams) -> HourlyAnalysisResponse:
        df, actual_id = self.load_cleaned_data(filters.dataset_id)
        vehicle_cols = self.detect_vehicle_categories(df)
        f_df = self.filter_dataframe(df, filters)

        vol_series = self.get_effective_volume_series(f_df, vehicle_cols, filters.vehicle_category)
        f_df = f_df.assign(_calc_volume=vol_series)

        # Group by hour
        hourly_points: List[HourlyDataPoint] = []
        observed_hours_volumes = {}

        # Scan 24 hours of day
        for hr in range(24):
            hr_sub = f_df[f_df["hour"] == hr]
            is_obs = len(hr_sub) > 0
            if is_obs:
                tot_vol = int(hr_sub["_calc_volume"].sum())
                cnt = len(hr_sub)
                avg_vol = round(float(tot_vol / cnt), 2)
                med_vol = round(float(hr_sub["_calc_volume"].median()), 2)
                observed_hours_volumes[hr] = avg_vol

                # Vehicle category breakdown (average per interval during this hour)
                cat_breakdown = {}
                for vc in vehicle_cols:
                    if vc in hr_sub.columns:
                        cat_breakdown[vc] = round(float(hr_sub[vc].mean()), 2)

                # Junction breakdown
                junc_breakdown = {}
                if "junction" in hr_sub.columns:
                    for junc, j_df in hr_sub.groupby("junction"):
                        junc_breakdown[str(junc)] = round(float(j_df["_calc_volume"].sum()), 2)

                hourly_points.append(
                    HourlyDataPoint(
                        hour=hr,
                        label=f"{hr:02d}:00",
                        total_volume=tot_vol,
                        observation_count=cnt,
                        average_volume=avg_vol,
                        median_volume=med_vol,
                        is_observed=True,
                        category_breakdown=cat_breakdown,
                        junction_breakdown=junc_breakdown,
                    )
                )
            else:
                hourly_points.append(
                    HourlyDataPoint(
                        hour=hr,
                        label=f"{hr:02d}:00",
                        total_volume=0,
                        observation_count=0,
                        average_volume=0.0,
                        median_volume=0.0,
                        is_observed=False,
                        category_breakdown={},
                        junction_breakdown={},
                    )
                )

        peak_hour = None
        peak_hour_vol = None
        lowest_hour = None
        lowest_hour_vol = None
        am_peak = None
        pm_peak = None

        if observed_hours_volumes:
            peak_hour = max(observed_hours_volumes, key=observed_hours_volumes.get)
            peak_hour_vol = observed_hours_volumes[peak_hour]
            lowest_hour = min(observed_hours_volumes, key=observed_hours_volumes.get)
            lowest_hour_vol = observed_hours_volumes[lowest_hour]

            # AM peak (07:00 - 11:00)
            am_hours = {h: v for h, v in observed_hours_volumes.items() if 7 <= h <= 11}
            if am_hours:
                am_peak = max(am_hours, key=am_hours.get)

            # PM peak (16:00 - 20:00)
            pm_hours = {h: v for h, v in observed_hours_volumes.items() if 16 <= h <= 20}
            if pm_hours:
                pm_peak = max(pm_hours, key=pm_hours.get)

            avg_overall = round(float(np.mean(list(observed_hours_volumes.values()))), 2)
        else:
            avg_overall = 0.0

        return HourlyAnalysisResponse(
            dataset_id=actual_id,
            peak_hour=peak_hour,
            peak_hour_volume=peak_hour_vol,
            lowest_hour=lowest_hour,
            lowest_hour_volume=lowest_hour_vol,
            am_peak_hour=am_peak,
            pm_peak_hour=pm_peak,
            average_hourly_volume=avg_overall,
            total_observed_hours=len(observed_hours_volumes),
            hourly_data=hourly_points,
        )

    # =========================================================================
    # 3. DAILY TRAFFIC ANALYSIS
    # =========================================================================
    def get_daily_analysis(self, filters: AnalyticsFilterParams) -> DailyAnalysisResponse:
        df, actual_id = self.load_cleaned_data(filters.dataset_id)
        vehicle_cols = self.detect_vehicle_categories(df)
        f_df = self.filter_dataframe(df, filters)

        vol_series = self.get_effective_volume_series(f_df, vehicle_cols, filters.vehicle_category)
        f_df = f_df.assign(_calc_volume=vol_series)

        if f_df.empty:
            return DailyAnalysisResponse(
                dataset_id=actual_id,
                total_dates=0,
                busiest_date=None,
                busiest_date_volume=None,
                quietest_date=None,
                quietest_date_volume=None,
                average_daily_volume=0.0,
                weekday_avg_volume=None,
                weekend_avg_volume=None,
                daily_data=[],
                coverage_note="No observations recorded for the specified criteria.",
            )

        daily_points: List[DailyDataPoint] = []
        date_totals = {}
        weekday_volumes = []
        weekend_volumes = []

        for d_str, d_sub in f_df.groupby("date", sort=True):
            tot_vol = int(d_sub["_calc_volume"].sum())
            cnt = len(d_sub)
            avg_int_vol = round(float(tot_vol / cnt), 2)
            d_name = str(d_sub["day_name"].iloc[0]) if "day_name" in d_sub.columns else ""
            is_wknd = bool(d_sub["is_weekend"].iloc[0]) if "is_weekend" in d_sub.columns else False

            date_totals[str(d_str)] = tot_vol
            if is_wknd:
                weekend_volumes.append(tot_vol)
            else:
                weekday_volumes.append(tot_vol)

            cat_breakdown = {}
            for vc in vehicle_cols:
                if vc in d_sub.columns:
                    cat_breakdown[vc] = int(d_sub[vc].sum())

            daily_points.append(
                DailyDataPoint(
                    date=str(d_str),
                    day_name=d_name,
                    is_weekend=is_wknd,
                    total_volume=tot_vol,
                    intervals_count=cnt,
                    average_interval_volume=avg_int_vol,
                    category_breakdown=cat_breakdown,
                )
            )

        busiest_date = max(date_totals, key=date_totals.get) if date_totals else None
        busiest_vol = date_totals.get(busiest_date) if busiest_date else None
        quietest_date = min(date_totals, key=date_totals.get) if date_totals else None
        quietest_vol = date_totals.get(quietest_date) if quietest_date else None
        avg_daily = round(float(np.mean(list(date_totals.values()))), 2) if date_totals else 0.0

        wkday_avg = round(float(np.mean(weekday_volumes)), 2) if weekday_volumes else None
        wknd_avg = round(float(np.mean(weekend_volumes)), 2) if weekend_volumes else None

        coverage_note = (
            f"Analyzed {len(daily_points)} active date(s). "
            "Averages reflect observed recording periods rather than interpolated 24-hour schedules."
        )

        return DailyAnalysisResponse(
            dataset_id=actual_id,
            total_dates=len(daily_points),
            busiest_date=busiest_date,
            busiest_date_volume=busiest_vol,
            quietest_date=quietest_date,
            quietest_date_volume=quietest_vol,
            average_daily_volume=avg_daily,
            weekday_avg_volume=wkday_avg,
            weekend_avg_volume=wknd_avg,
            daily_data=daily_points,
            coverage_note=coverage_note,
        )

    # =========================================================================
    # 4. JUNCTION-WISE ANALYSIS
    # =========================================================================
    def get_junction_analysis(self, filters: AnalyticsFilterParams) -> JunctionAnalysisResponse:
        df, actual_id = self.load_cleaned_data(filters.dataset_id)
        vehicle_cols = self.detect_vehicle_categories(df)
        f_df = self.filter_dataframe(df, filters)

        vol_series = self.get_effective_volume_series(f_df, vehicle_cols, filters.vehicle_category)
        f_df = f_df.assign(_calc_volume=vol_series)
        total_observed_volume = int(f_df["_calc_volume"].sum()) if not f_df.empty else 0

        # Gather observed junctions
        observed_junction_names = f_df["junction"].dropna().unique().tolist() if "junction" in f_df.columns else []

        # Merge with known reference Pune junctions
        all_junctions = list(observed_junction_names)
        for kj in KNOWN_PUNE_JUNCTIONS:
            if kj not in all_junctions:
                all_junctions.append(kj)

        junction_items: List[JunctionItem] = []
        observed_count = 0

        for j_name in all_junctions:
            j_sub = f_df[f_df["junction"].str.lower() == j_name.lower()] if "junction" in f_df.columns else pd.DataFrame()
            if not j_sub.empty:
                observed_count += 1
                j_vol = int(j_sub["_calc_volume"].sum())
                pct = round((j_vol / total_observed_volume * 100), 2) if total_observed_volume > 0 else 0.0
                cams = sorted(j_sub["camera_id"].dropna().unique().tolist()) if "camera_id" in j_sub.columns else []
                dirs = sorted(j_sub["direction"].dropna().unique().tolist()) if "direction" in j_sub.columns else []

                v_breakdown = {}
                for vc in vehicle_cols:
                    if vc in j_sub.columns:
                        v_breakdown[vc] = int(j_sub[vc].sum())

                # Hourly distribution
                hr_dist = []
                for hr, hr_sub in j_sub.groupby("hour", sort=True):
                    hr_dist.append({"hour": int(hr), "volume": int(hr_sub["_calc_volume"].sum())})

                junction_items.append(
                    JunctionItem(
                        junction_name=j_name,
                        is_observed=True,
                        total_volume=j_vol,
                        percentage_of_total=pct,
                        camera_count=len(cams),
                        cameras=cams,
                        directions=dirs,
                        vehicle_breakdown=v_breakdown,
                        hourly_distribution=hr_dist,
                        observation_count=len(j_sub),
                        coverage_status="Observed",
                    )
                )
            else:
                junction_items.append(
                    JunctionItem(
                        junction_name=j_name,
                        is_observed=False,
                        total_volume=0,
                        percentage_of_total=0.0,
                        camera_count=0,
                        cameras=[],
                        directions=[],
                        vehicle_breakdown={},
                        hourly_distribution=[],
                        observation_count=0,
                        coverage_status="No recordings in current observation window",
                    )
                )

        # Sort: observed first by volume descending, then unobserved alphabetically
        junction_items.sort(key=lambda x: (not x.is_observed, -x.total_volume, x.junction_name))

        return JunctionAnalysisResponse(
            dataset_id=actual_id,
            total_junctions_observed=observed_count,
            junctions=junction_items,
        )

    # =========================================================================
    # 5. VEHICLE CATEGORY ANALYSIS
    # =========================================================================
    def get_vehicle_analysis(self, filters: AnalyticsFilterParams) -> VehicleAnalysisResponse:
        df, actual_id = self.load_cleaned_data(filters.dataset_id)
        vehicle_cols = self.detect_vehicle_categories(df)
        f_df = self.filter_dataframe(df, filters)

        if f_df.empty or not vehicle_cols:
            return VehicleAnalysisResponse(
                dataset_id=actual_id,
                total_vehicles=0,
                categories=[],
            )

        cat_totals = {}
        for vc in vehicle_cols:
            cat_totals[vc] = int(f_df[vc].sum()) if vc in f_df.columns else 0

        grand_total = sum(cat_totals.values())
        cat_items: List[VehicleCategoryItem] = []

        for vc in vehicle_cols:
            tot = cat_totals[vc]
            pct = round((tot / grand_total * 100), 2) if grand_total > 0 else 0.0
            d_name = vc.replace("_", " ").title()

            # Hourly trend
            h_trend = []
            if "hour" in f_df.columns and vc in f_df.columns:
                for hr, hr_sub in f_df.groupby("hour", sort=True):
                    h_trend.append({"hour": int(hr), "count": int(hr_sub[vc].sum())})

            # Junction split
            j_split = {}
            if "junction" in f_df.columns and vc in f_df.columns:
                for junc, j_sub in f_df.groupby("junction"):
                    j_split[str(junc)] = int(j_sub[vc].sum())

            # Direction split
            d_split = {}
            if "direction" in f_df.columns and vc in f_df.columns:
                for direct, d_sub in f_df.groupby("direction"):
                    d_split[str(direct)] = int(d_sub[vc].sum())

            cat_items.append(
                VehicleCategoryItem(
                    category=vc,
                    display_name=d_name,
                    total_count=tot,
                    percentage=pct,
                    hourly_trend=h_trend,
                    junction_split=j_split,
                    direction_split=d_split,
                )
            )

        cat_items.sort(key=lambda x: -x.total_count)

        return VehicleAnalysisResponse(
            dataset_id=actual_id,
            total_vehicles=grand_total,
            categories=cat_items,
        )

    # =========================================================================
    # 6. TRAFFIC HEATMAP ANALYSIS
    # =========================================================================
    def get_heatmap_data(self, filters: AnalyticsFilterParams) -> HeatmapResponse:
        df, actual_id = self.load_cleaned_data(filters.dataset_id)
        vehicle_cols = self.detect_vehicle_categories(df)
        f_df = self.filter_dataframe(df, filters)

        vol_series = self.get_effective_volume_series(f_df, vehicle_cols, filters.vehicle_category)
        f_df = f_df.assign(_calc_volume=vol_series)

        dates = sorted(f_df["date"].dropna().unique().tolist()) if "date" in f_df.columns else []
        hours = list(range(24))

        if not dates or f_df.empty:
            return HeatmapResponse(
                dataset_id=actual_id,
                dates=[],
                hours=hours,
                min_volume=0.0,
                max_volume=0.0,
                quartiles={"p25": 0.0, "p50": 0.0, "p75": 0.0, "p90": 0.0},
                cells=[],
            )

        # Aggregate observed volume per (date, hour)
        grouped = f_df.groupby(["date", "hour"])["_calc_volume"].sum()
        observed_volumes = [float(v) for v in grouped.values if v > 0]

        if observed_volumes:
            min_v = float(np.min(observed_volumes))
            max_v = float(np.max(observed_volumes))
            p25 = float(np.percentile(observed_volumes, 25))
            p50 = float(np.percentile(observed_volumes, 50))
            p75 = float(np.percentile(observed_volumes, 75))
            p90 = float(np.percentile(observed_volumes, 90))
        else:
            min_v = max_v = p25 = p50 = p75 = p90 = 0.0

        cells: List[HeatmapCell] = []
        for d in dates:
            for hr in hours:
                is_observed = (d, hr) in grouped.index
                vol = float(grouped[(d, hr)]) if is_observed else None

                # Dynamic intensity determination
                if not is_observed or vol is None:
                    intensity = "unobserved"
                elif vol < p25:
                    intensity = "low"
                elif vol < p50:
                    intensity = "moderate"
                elif vol < p75:
                    intensity = "high"
                else:
                    intensity = "severe"

                cells.append(
                    HeatmapCell(
                        date=d,
                        hour=hr,
                        label=f"{hr:02d}:00",
                        volume=vol,
                        is_observed=is_observed,
                        intensity_level=intensity,
                    )
                )

        return HeatmapResponse(
            dataset_id=actual_id,
            dates=dates,
            hours=hours,
            min_volume=min_v,
            max_volume=max_v,
            quartiles={"p25": p25, "p50": p50, "p75": p75, "p90": p90},
            cells=cells,
        )

    # =========================================================================
    # 7. DIRECTION-WISE TRAFFIC ANALYSIS
    # =========================================================================
    def get_directional_analysis(self, filters: AnalyticsFilterParams) -> DirectionAnalysisResponse:
        df, actual_id = self.load_cleaned_data(filters.dataset_id)
        vehicle_cols = self.detect_vehicle_categories(df)
        f_df = self.filter_dataframe(df, filters)

        vol_series = self.get_effective_volume_series(f_df, vehicle_cols, filters.vehicle_category)
        f_df = f_df.assign(_calc_volume=vol_series)

        if f_df.empty or "direction" not in f_df.columns:
            return DirectionAnalysisResponse(dataset_id=actual_id, directions=[])

        total_volume = int(f_df["_calc_volume"].sum())
        dir_items: List[DirectionItem] = []

        for d_name, d_sub in f_df.groupby("direction"):
            d_vol = int(d_sub["_calc_volume"].sum())
            pct = round((d_vol / total_volume * 100), 2) if total_volume > 0 else 0.0

            v_breakdown = {}
            for vc in vehicle_cols:
                if vc in d_sub.columns:
                    v_breakdown[vc] = int(d_sub[vc].sum())

            j_breakdown = {}
            if "junction" in d_sub.columns:
                for junc, j_sub in d_sub.groupby("junction"):
                    j_breakdown[str(junc)] = int(j_sub["_calc_volume"].sum())

            dir_items.append(
                DirectionItem(
                    direction=str(d_name),
                    total_volume=d_vol,
                    percentage=pct,
                    vehicle_breakdown=v_breakdown,
                    junction_breakdown=j_breakdown,
                )
            )

        dir_items.sort(key=lambda x: -x.total_volume)
        return DirectionAnalysisResponse(dataset_id=actual_id, directions=dir_items)

    # =========================================================================
    # 8. DESCRIPTIVE STATISTICS & CORRELATION ANALYSIS
    # =========================================================================
    def get_statistical_analysis(self, filters: AnalyticsFilterParams) -> StatisticalAnalysisResponse:
        df, actual_id = self.load_cleaned_data(filters.dataset_id)
        vehicle_cols = self.detect_vehicle_categories(df)
        f_df = self.filter_dataframe(df, filters)

        vol_series = self.get_effective_volume_series(f_df, vehicle_cols, filters.vehicle_category)
        f_df = f_df.assign(_calc_volume=vol_series)

        metrics_dict: Dict[str, DescriptiveMetric] = {}
        target_columns = ["_calc_volume"] + [c for c in vehicle_cols if c in f_df.columns]

        for col in target_columns:
            key_name = "total_vehicles" if col == "_calc_volume" else col
            s = f_df[col].dropna()
            if len(s) > 0:
                mean_v = float(s.mean())
                med_v = float(s.median())
                std_v = float(s.std(ddof=1)) if len(s) > 1 else 0.0
                var_v = float(s.var(ddof=1)) if len(s) > 1 else 0.0
                min_v = float(s.min())
                max_v = float(s.max())
                q1_v = float(s.quantile(0.25))
                q3_v = float(s.quantile(0.75))
                iqr_v = float(q3_v - q1_v)
                skew_v = float(s.skew()) if len(s) > 2 and std_v > 0 else 0.0

                metrics_dict[key_name] = DescriptiveMetric(
                    mean=round(mean_v, 2),
                    median=round(med_v, 2),
                    std=round(std_v, 2),
                    variance=round(var_v, 2),
                    min=round(min_v, 2),
                    max=round(max_v, 2),
                    q1=round(q1_v, 2),
                    q3=round(q3_v, 2),
                    iqr=round(iqr_v, 2),
                    skewness=round(skew_v, 2),
                )
            else:
                metrics_dict[key_name] = DescriptiveMetric(
                    mean=0.0, median=0.0, std=0.0, variance=0.0, min=0.0, max=0.0, q1=0.0, q3=0.0, iqr=0.0, skewness=0.0
                )

        # Correlation Matrix among vehicle categories
        corr_cols = [c for c in vehicle_cols if c in f_df.columns]
        if len(corr_cols) > 0 and len(f_df) > 1:
            corr_df = f_df[corr_cols].corr(method="pearson").fillna(0.0)
            corr_matrix = corr_df.values.round(3).tolist()
        else:
            corr_cols = []
            corr_matrix = []

        disclaimer = (
            "Statistical Note: Vehicle correlation coefficients measure synchronous volume changes across "
            "common observation timestamps. High correlation indicates simultaneous flow changes rather than "
            "causative vehicle modal shift or inter-modal substitution."
        )

        return StatisticalAnalysisResponse(
            dataset_id=actual_id,
            sample_size=len(f_df),
            metrics=metrics_dict,
            correlation_columns=corr_cols,
            correlation_matrix=corr_matrix,
            disclaimer=disclaimer,
        )

    # =========================================================================
    # 9. FACTUAL PATTERN INSIGHTS ENGINE
    # =========================================================================
    def get_analytical_insights(self, filters: AnalyticsFilterParams) -> InsightsResponse:
        df, actual_id = self.load_cleaned_data(filters.dataset_id)
        vehicle_cols = self.detect_vehicle_categories(df)
        f_df = self.filter_dataframe(df, filters)

        vol_series = self.get_effective_volume_series(f_df, vehicle_cols, filters.vehicle_category)
        f_df = f_df.assign(_calc_volume=vol_series)

        insights: List[InsightItem] = []
        now_str = datetime.now(timezone.utc).isoformat()

        if f_df.empty:
            insights.append(
                InsightItem(
                    id="ins_no_data",
                    category="coverage",
                    title="No Data Available",
                    description="No traffic records match the current filter parameters.",
                    metric_value="0 intervals",
                    severity="warning",
                    timestamp=now_str,
                )
            )
            return InsightsResponse(dataset_id=actual_id, generated_at=now_str, insights=insights)

        # 1. Peak Observation Interval
        peak_idx = f_df["_calc_volume"].idxmax()
        peak_val = int(f_df.loc[peak_idx, "_calc_volume"])
        avg_val = float(f_df["_calc_volume"].mean())
        pct_above = round(((peak_val - avg_val) / avg_val * 100), 1) if avg_val > 0 else 0.0
        ts_str = str(f_df.loc[peak_idx].get("parsed_timestamp", f_df.loc[peak_idx].get("timestamp", "")))
        junc_str = str(f_df.loc[peak_idx].get("junction", "Target Junction"))

        insights.append(
            InsightItem(
                id="ins_peak_interval",
                category="peak_hours",
                title="Peak Traffic Surge",
                description=(
                    f"Peak interval recorded at {ts_str} at {junc_str} with {peak_val} vehicles, "
                    f"exceeding the baseline interval average of {avg_val:.1f} by {pct_above}%."
                ),
                metric_value=f"{peak_val} veh (+{pct_above}%)",
                severity="warning" if pct_above > 40 else "info",
                timestamp=ts_str,
            )
        )

        # 2. Dominant Vehicle Category
        if vehicle_cols:
            cat_sums = {c: int(f_df[c].sum()) for c in vehicle_cols if c in f_df.columns}
            total_cat_sum = sum(cat_sums.values())
            if total_cat_sum > 0:
                top_cat = max(cat_sums, key=cat_sums.get)
                top_val = cat_sums[top_cat]
                top_pct = round((top_val / total_cat_sum * 100), 1)
                display_cat = top_cat.replace("_", " ").title()

                insights.append(
                    InsightItem(
                        id="ins_dominant_category",
                        category="modal_split",
                        title=f"{display_cat} Modal Dominance",
                        description=(
                            f"{display_cat} accounts for {top_pct}% of total observed traffic "
                            f"({top_val:,} of {total_cat_sum:,} vehicles)."
                        ),
                        metric_value=f"{top_pct}% modal share",
                        severity="info",
                        timestamp=now_str,
                    )
                )

        # 3. Junction Distribution & Missing Coverage
        if "junction" in f_df.columns:
            observed_juncs = f_df["junction"].dropna().unique().tolist()
            unobserved_known = [kj for kj in KNOWN_PUNE_JUNCTIONS if kj not in observed_juncs]

            if unobserved_known:
                insights.append(
                    InsightItem(
                        id="ins_unobserved_junctions",
                        category="coverage",
                        title="Observation Coverage Advisory",
                        description=(
                            f"Current dataset active coverage includes {len(observed_juncs)} junction(s). "
                            f"Known Pune junctions pending upload/records: {', '.join(unobserved_known)}."
                        ),
                        metric_value=f"{len(observed_juncs)}/{len(KNOWN_PUNE_JUNCTIONS)} junctions",
                        severity="warning",
                        timestamp=now_str,
                    )
                )

            # Busiest junction
            j_totals = f_df.groupby("junction")["_calc_volume"].sum()
            if len(j_totals) > 1:
                busiest_j = j_totals.idxmax()
                busiest_v = int(j_totals.max())
                busiest_pct = round((busiest_v / j_totals.sum() * 100), 1)
                insights.append(
                    InsightItem(
                        id="ins_junction_share",
                        category="junction_flow",
                        title="Junction Flow Concentration",
                        description=f"{busiest_j} captures {busiest_pct}% of all recorded traffic volume.",
                        metric_value=f"{busiest_pct}% volume",
                        severity="info",
                        timestamp=now_str,
                    )
                )

        # 4. Hourly Peak Period
        if "hour" in f_df.columns:
            hr_totals = f_df.groupby("hour")["_calc_volume"].sum()
            if not hr_totals.empty:
                b_hr = int(hr_totals.idxmax())
                b_hr_vol = int(hr_totals.max())
                insights.append(
                    InsightItem(
                        id="ins_busiest_hour",
                        category="peak_hours",
                        title="Diurnal Peak Window",
                        description=f"Hour {b_hr:02d}:00 exhibits the heaviest aggregate concentration with {b_hr_vol:,} vehicles recorded.",
                        metric_value=f"{b_hr:02d}:00 peak",
                        severity="info",
                        timestamp=now_str,
                    )
                )

        # 5. Directional Balance
        if "direction" in f_df.columns:
            dir_totals = f_df.groupby("direction")["_calc_volume"].sum()
            if len(dir_totals) > 1:
                top_dir = dir_totals.idxmax()
                top_dir_pct = round((dir_totals.max() / dir_totals.sum() * 100), 1)
                insights.append(
                    InsightItem(
                        id="ins_direction_balance",
                        category="directional",
                        title="Directional Asymmetry",
                        description=f"{top_dir} carries the majority of traffic flow ({top_dir_pct}% of directional counts).",
                        metric_value=f"{top_dir_pct}% share",
                        severity="info",
                        timestamp=now_str,
                    )
                )

        return InsightsResponse(
            dataset_id=actual_id,
            generated_at=now_str,
            insights=insights,
        )

    # =========================================================================
    # 10. EXPORT DATA
    # =========================================================================
    def export_data(self, filters: AnalyticsFilterParams, export_format: str = "csv") -> Tuple[bytes, str, str]:
        """
        Exports filtered dataset as CSV or a consolidated JSON summary package.
        Returns: (bytes_content, media_type, filename)
        """
        fmt = export_format.strip().lower()
        df, actual_id = self.load_cleaned_data(filters.dataset_id)
        f_df = self.filter_dataframe(df, filters)
        timestamp_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

        if fmt == "json":
            overview = self.get_overview(filters).model_dump()
            hourly = self.get_hourly_analysis(filters).model_dump()
            daily = self.get_daily_analysis(filters).model_dump()
            junctions = self.get_junction_analysis(filters).model_dump()
            vehicles = self.get_vehicle_analysis(filters).model_dump()
            stats = self.get_statistical_analysis(filters).model_dump()
            insights = self.get_analytical_insights(filters).model_dump()

            export_payload = {
                "export_metadata": {
                    "dataset_id": actual_id,
                    "exported_at": datetime.now(timezone.utc).isoformat(),
                    "filters_applied": filters.model_dump(),
                    "total_records": len(f_df),
                },
                "overview": overview,
                "hourly_analysis": hourly,
                "daily_analysis": daily,
                "junction_analysis": junctions,
                "vehicle_analysis": vehicles,
                "descriptive_statistics": stats,
                "pattern_insights": insights,
            }
            json_bytes = json.dumps(export_payload, indent=2).encode("utf-8")
            filename = f"trafficsense_eda_{actual_id}_{timestamp_str}.json"
            return json_bytes, "application/json", filename

        else:
            # Default CSV export
            csv_buffer = io.StringIO()
            f_df.to_csv(csv_buffer, index=False)
            csv_bytes = csv_buffer.getvalue().encode("utf-8")
            filename = f"trafficsense_eda_records_{actual_id}_{timestamp_str}.csv"
            return csv_bytes, "text/csv", filename


# Singleton service instance
analytics_service = AnalyticsService()
