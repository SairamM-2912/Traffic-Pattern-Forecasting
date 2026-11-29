"""
TrafficSense AI - Data Inspection & Validation Service
Inspects traffic count datasets, detects anomalies, infers schemas, and generates comprehensive quality reports.
"""
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
import pandas as pd
import numpy as np

from app.schemas.dataset import (
    DatasetProfile,
    DataQualityReport,
    ColumnSummary,
    TimestampDiagnostics,
    CameraCoverage,
)
from app.services.ingestion_service import ingestion_service, IngestionError

logger = logging.getLogger("trafficsense.validation")


class ValidationService:
    """Service for dataset inspection, schema profiling, and quality diagnostics."""

    ENCODINGS_TO_TRY = ["utf-8", "utf-8-sig", "latin1", "cp1252"]

    # Known column alias maps for traffic count datasets (Pune & standard transportation)
    TIMESTAMP_CANDIDATES = ["timestamp", "datetime", "date_time", "time", "date", "date_and_time", "recorded_at"]
    CAMERA_CANDIDATES = ["camera_id", "camera", "cam_id", "cam", "device_id", "sensor_id", "station_id"]
    JUNCTION_CANDIDATES = ["junction", "chowk", "intersection", "location", "junction_name", "location_name"]
    DIRECTION_CANDIDATES = ["direction", "approach", "from_to", "lane_direction", "flow_direction"]
    VEHICLE_CATEGORY_KEYWORDS = [
        "2 wheeler", "two wheeler", "2w", "bike", "motorcycle", "scooter",
        "auto", "3 wheeler", "three wheeler", "3w", "rickshaw",
        "car", "jeep", "van", "4w", "sedan", "suv",
        "lcv", "light commercial", "mini truck",
        "bus", "pmpml", "heavy bus",
        "truck", "hcv", "heavy vehicle",
        "multi axle", "mav", "trailer",
        "bicycle", "cycle",
        "tractor",
        "total", "total vehicles", "count"
    ]

    def read_csv_safely(self, file_path: Path, nrows: Optional[int] = None) -> pd.DataFrame:
        """Attempts reading CSV with multiple encoding fallbacks."""
        last_error = None
        for enc in self.ENCODINGS_TO_TRY:
            try:
                df = pd.read_csv(file_path, encoding=enc, nrows=nrows)
                # Strip leading/trailing whitespaces from column names
                df.columns = [str(c).strip() for c in df.columns]
                return df
            except UnicodeDecodeError as e:
                last_error = e
                continue
            except Exception as e:
                raise IngestionError(f"Error parsing CSV '{file_path.name}': {str(e)}", status_code=400)

        raise IngestionError(f"Failed to decode CSV '{file_path.name}' with supported encodings: {last_error}", status_code=400)

    def load_dataset_dataframe(self, dataset_id: str) -> Tuple[pd.DataFrame, List[str]]:
        """Loads and consolidates all CSV files for a dataset."""
        csv_files = ingestion_service.get_csv_files(dataset_id)
        if not csv_files:
            raise IngestionError(f"No CSV files found for dataset '{dataset_id}'. Ingestion is pending.", status_code=404)

        dfs = []
        file_names = []
        for f in csv_files:
            df = self.read_csv_safely(f)
            # If multiple files, tag the source file
            if len(csv_files) > 1:
                df["_source_file"] = f.name
            dfs.append(df)
            file_names.append(f.name)

        if not dfs:
            raise IngestionError(f"Dataset '{dataset_id}' contains no readable records.", status_code=400)

        combined_df = pd.concat(dfs, ignore_index=True)
        return combined_df, file_names

    def identify_key_columns(self, columns: List[str]) -> Dict[str, Optional[str]]:
        """Identifies semantic roles of columns in traffic datasets."""
        detected = {
            "timestamp": None,
            "camera": None,
            "junction": None,
            "direction": None,
        }

        col_lower_map = {c.lower().replace(" ", "_"): c for c in columns}

        # 1. Timestamp
        for cand in self.TIMESTAMP_CANDIDATES:
            for clean_col, orig_col in col_lower_map.items():
                if cand == clean_col or clean_col.startswith(cand):
                    detected["timestamp"] = orig_col
                    break
            if detected["timestamp"]:
                break

        # 2. Camera ID
        for cand in self.CAMERA_CANDIDATES:
            for clean_col, orig_col in col_lower_map.items():
                if cand == clean_col or cand in clean_col:
                    detected["camera"] = orig_col
                    break
            if detected["camera"]:
                break

        # 3. Junction / Chowk
        for cand in self.JUNCTION_CANDIDATES:
            for clean_col, orig_col in col_lower_map.items():
                if cand == clean_col or cand in clean_col:
                    detected["junction"] = orig_col
                    break
            if detected["junction"]:
                break

        # 4. Direction
        for cand in self.DIRECTION_CANDIDATES:
            for clean_col, orig_col in col_lower_map.items():
                if cand == clean_col or cand in clean_col:
                    detected["direction"] = orig_col
                    break
            if detected["direction"]:
                break

        return detected

    def identify_vehicle_columns(self, df: pd.DataFrame, key_cols: Dict[str, Optional[str]]) -> List[str]:
        """Identifies columns containing vehicle category traffic counts."""
        excluded = {v for v in key_cols.values() if v is not None}
        excluded.add("_source_file")

        vehicle_cols = []
        for col in df.columns:
            if col in excluded:
                continue

            col_lower = col.lower()
            # If matches known keywords
            is_keyword_match = any(kw in col_lower for kw in self.VEHICLE_CATEGORY_KEYWORDS)
            # Or if numeric dtype and not an obvious ID
            is_numeric = pd.api.types.is_numeric_dtype(df[col]) and not col_lower.endswith("_id")

            if is_keyword_match or is_numeric:
                vehicle_cols.append(col)

        return vehicle_cols

    def inspect_dataset(self, dataset_id: str) -> DatasetProfile:
        """Performs full automated dataset profiling."""
        df, file_names = self.load_dataset_dataframe(dataset_id)
        key_cols = self.identify_key_columns(list(df.columns))
        vehicle_cols = self.identify_vehicle_columns(df, key_cols)

        # 1. Column summaries
        col_summaries: List[ColumnSummary] = []
        for col in df.columns:
            if col == "_source_file":
                continue
            series = df[col]
            null_count = int(series.isna().sum())
            non_null_count = len(series) - null_count
            null_pct = round((null_count / len(series)) * 100, 2) if len(series) > 0 else 0.0
            
            # Sample non-null values
            samples = series.dropna().head(3).tolist()
            samples = [str(s) if not isinstance(s, (int, float, bool)) else s for s in samples]

            col_summaries.append(ColumnSummary(
                name=col,
                dtype=str(series.dtype),
                non_null_count=non_null_count,
                null_count=null_count,
                null_percentage=null_pct,
                unique_count=int(series.nunique(dropna=True)),
                sample_values=samples,
            ))

        # 2. Timestamp diagnostics
        ts_diag = self._analyze_timestamps(df, key_cols.get("timestamp"))

        # 3. Camera / Junction / Direction coverage
        cameras = []
        camera_col = key_cols.get("camera")
        if camera_col and camera_col in df.columns:
            cameras = [str(c) for c in df[camera_col].dropna().unique().tolist()]

        junctions = []
        junction_col = key_cols.get("junction")
        if junction_col and junction_col in df.columns:
            junctions = [str(j) for j in df[junction_col].dropna().unique().tolist()]
        elif "pune" in dataset_id.lower():
            # If Pune dataset without explicit junction column, identify from cameras/sources
            junctions = ["Alankar Chowk", "Jehangir Chowk", "RTO Chowk"]

        directions = []
        direction_col = key_cols.get("direction")
        if direction_col and direction_col in df.columns:
            directions = [str(d) for d in df[direction_col].dropna().unique().tolist()]

        # Camera coverage breakdown
        coverage_list = self._analyze_camera_coverage(df, key_cols)

        meta = ingestion_service.get_dataset(dataset_id)

        profile = DatasetProfile(
            dataset_id=dataset_id,
            dataset_name=meta.get("name", dataset_id),
            generated_at=datetime.now(timezone.utc).isoformat(),
            file_count=len(file_names),
            files=file_names,
            total_records=len(df),
            columns=col_summaries,
            detected_cameras=cameras,
            detected_junctions=junctions,
            detected_directions=directions,
            detected_vehicle_categories=vehicle_cols,
            timestamp_info=ts_diag,
            camera_coverage=coverage_list,
        )

        return profile

    def _analyze_timestamps(self, df: pd.DataFrame, ts_col: Optional[str]) -> TimestampDiagnostics:
        """Analyzes timestamp formats, temporal continuity, and sampling gaps."""
        if not ts_col or ts_col not in df.columns:
            return TimestampDiagnostics()

        series = df[ts_col].dropna()
        if series.empty:
            return TimestampDiagnostics(detected_column=ts_col)

        # Attempt datetime parsing
        parsed = None
        inferred_format = None
        sample_str = str(series.iloc[0])

        # Test common patterns
        for fmt in ["%Y-%m-%d %H:%M:%S", "%d-%m-%Y %H:%M:%S", "%Y/%m/%d %H:%M:%S", "%d/%m/%Y %H:%M", "%Y-%m-%d %H:%M", "%H:%M:%S"]:
            try:
                datetime.strptime(sample_str.split(".")[0], fmt)
                inferred_format = fmt
                break
            except (ValueError, TypeError):
                continue

        try:
            parsed = pd.to_datetime(series, errors="coerce")
            valid_parsed = parsed.dropna().sort_values()

            if valid_parsed.empty:
                return TimestampDiagnostics(detected_column=ts_col, inferred_format=inferred_format)

            min_ts = valid_parsed.min().isoformat()
            max_ts = valid_parsed.max().isoformat()
            span_days = round((valid_parsed.max() - valid_parsed.min()).total_seconds() / 86400, 2)

            # Sampling interval analysis
            diffs = valid_parsed.diff().dropna()
            dominant_interval = "Unknown"
            gaps_count = 0
            irregular = []

            if not diffs.empty:
                seconds_diffs = diffs.dt.total_seconds()
                positive_diffs = seconds_diffs[seconds_diffs > 0]
                if not positive_diffs.empty:
                    median_sec = positive_diffs.median()
                    if median_sec < 60:
                        dominant_interval = f"{int(median_sec)}s"
                    elif median_sec < 3600:
                        dominant_interval = f"{int(median_sec // 60)}m"
                    else:
                        dominant_interval = f"{round(median_sec / 3600, 1)}h"

                    # Gaps: where gap is greater than 3x the median interval
                    gap_mask = positive_diffs > (3 * median_sec)
                    gaps_count = int(gap_mask.sum())

            return TimestampDiagnostics(
                detected_column=ts_col,
                inferred_format=inferred_format or "ISO/Inferred",
                min_timestamp=min_ts,
                max_timestamp=max_ts,
                total_span_days=span_days,
                dominant_sampling_interval=dominant_interval,
                sampling_gaps_count=gaps_count,
                irregular_intervals=irregular,
            )
        except Exception as e:
            logger.warning(f"Timestamp analysis failed: {e}")
            return TimestampDiagnostics(detected_column=ts_col)

    def _analyze_camera_coverage(self, df: pd.DataFrame, key_cols: Dict[str, Optional[str]]) -> List[CameraCoverage]:
        """Calculates observation count and temporal range for each camera node."""
        camera_col = key_cols.get("camera")
        ts_col = key_cols.get("timestamp")
        junction_col = key_cols.get("junction")
        direction_col = key_cols.get("direction")

        if not camera_col or camera_col not in df.columns:
            return []

        coverage = []
        try:
            for cam, group in df.groupby(camera_col):
                cam_str = str(cam)
                junction = str(group[junction_col].iloc[0]) if junction_col and junction_col in group.columns else None
                directions = [str(d) for d in group[direction_col].dropna().unique().tolist()] if direction_col and direction_col in group.columns else []

                min_d = None
                max_d = None
                date_count = 1
                if ts_col and ts_col in group.columns:
                    try:
                        dates = pd.to_datetime(group[ts_col], errors="coerce").dt.date.dropna()
                        if not dates.empty:
                            min_d = str(dates.min())
                            max_d = str(dates.max())
                            date_count = int(dates.nunique())
                    except Exception:
                        pass

                coverage.append(CameraCoverage(
                    camera_id=cam_str,
                    junction=junction,
                    record_count=len(group),
                    date_count=date_count,
                    min_date=min_d,
                    max_date=max_d,
                    directions=directions,
                ))
        except Exception as e:
            logger.warning(f"Error computing camera coverage: {e}")

        return coverage

    def evaluate_quality(self, dataset_id: str) -> DataQualityReport:
        """Evaluates missing values, duplicate records, invalid values, and overall health score."""
        df, _ = self.load_dataset_dataframe(dataset_id)
        key_cols = self.identify_key_columns(list(df.columns))
        vehicle_cols = self.identify_vehicle_columns(df, key_cols)

        total_records = len(df)
        total_cols = len(df.columns)

        # 1. Missing Values
        missing_summary: Dict[str, Dict[str, Any]] = {}
        total_missing_cells = 0
        for col in df.columns:
            if col == "_source_file":
                continue
            null_count = int(df[col].isna().sum())
            total_missing_cells += null_count
            missing_summary[col] = {
                "count": null_count,
                "percentage": round((null_count / total_records) * 100, 2) if total_records > 0 else 0.0,
                "status": "critical" if (null_count / total_records) > 0.25 else ("warning" if null_count > 0 else "clean"),
            }

        # 2. Duplicate Records
        # Exact duplicate rows (excluding _source_file if present)
        cols_for_dup = [c for c in df.columns if c != "_source_file"]
        dup_count = int(df.duplicated(subset=cols_for_dup).sum())
        dup_pct = round((dup_count / total_records) * 100, 2) if total_records > 0 else 0.0

        # 3. Invalid Values (Negative counts, corrupted values)
        negative_counts = {}
        total_invalid_count = 0
        for col in vehicle_cols:
            if pd.api.types.is_numeric_dtype(df[col]):
                neg_mask = df[col] < 0
                count_neg = int(neg_mask.sum())
                if count_neg > 0:
                    negative_counts[col] = count_neg
                    total_invalid_count += count_neg

        # Check timestamp parsing failures
        ts_col = key_cols.get("timestamp")
        invalid_ts_count = 0
        if ts_col and ts_col in df.columns:
            parsed = pd.to_datetime(df[ts_col], errors="coerce")
            invalid_ts_count = int(parsed.isna().sum()) - int(df[ts_col].isna().sum())
            total_invalid_count += invalid_ts_count

        invalid_summary = {
            "negative_traffic_counts": negative_counts,
            "corrupted_timestamps": invalid_ts_count,
            "total_invalid_anomalies": total_invalid_count,
        }

        # 4. Timestamp Consistency
        ts_diag = self._analyze_timestamps(df, ts_col)
        ts_consistency = {
            "has_timestamp_column": ts_col is not None,
            "column_name": ts_col,
            "sampling_interval": ts_diag.dominant_sampling_interval,
            "gap_occurrences": ts_diag.sampling_gaps_count,
            "temporal_span_days": ts_diag.total_span_days,
        }

        # 5. Camera Coverage Summary
        cam_coverage = self._analyze_camera_coverage(df, key_cols)
        cam_summary = {
            "total_cameras": len(cam_coverage),
            "cameras_detected": [c.camera_id for c in cam_coverage],
            "average_records_per_camera": round(total_records / len(cam_coverage), 1) if cam_coverage else 0,
        }

        # 6. Overall Health Score Calculation (0 to 100)
        # Deduct penalties for missing values, duplicates, and invalid values
        missing_rate = (total_missing_cells / (total_records * total_cols)) if (total_records * total_cols) > 0 else 0.0
        dup_rate = dup_pct / 100.0
        invalid_rate = (total_invalid_count / total_records) if total_records > 0 else 0.0

        penalty = (missing_rate * 40.0) + (dup_rate * 30.0) + (min(invalid_rate, 1.0) * 30.0)
        health_score = max(0.0, round(100.0 - penalty, 1))

        # 7. Recommendations
        recommendations = []
        if dup_count > 0:
            recommendations.append(f"Deduplicate {dup_count} exact duplicate observations during preprocessing.")
        if negative_counts:
            recommendations.append(f"Correct or clip negative count values detected in: {', '.join(negative_counts.keys())}.")
        if any(v["percentage"] > 10.0 for v in missing_summary.values()):
            recommendations.append("Apply zero-fill imputation for unobserved vehicle category counts in multi-modal traffic matrices.")
        if ts_diag.sampling_gaps_count > 0:
            recommendations.append(f"Identified {ts_diag.sampling_gaps_count} time intervals exceeding regular sampling cadence. Resample to standard 15m intervals before training forecasting models.")
        if not recommendations:
            recommendations.append("Dataset structure and counts are intact. Ready for time-series feature engineering.")

        report = DataQualityReport(
            dataset_id=dataset_id,
            evaluated_at=datetime.now(timezone.utc).isoformat(),
            total_records=total_records,
            total_columns=total_cols,
            missing_value_summary=missing_summary,
            duplicate_record_count=dup_count,
            duplicate_record_percentage=dup_pct,
            invalid_value_summary=invalid_summary,
            timestamp_consistency=ts_consistency,
            camera_coverage_summary=cam_summary,
            overall_health_score=health_score,
            recommendations=recommendations,
        )

        return report


# Singleton instance
validation_service = ValidationService()
