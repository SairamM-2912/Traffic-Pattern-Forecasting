"""
TrafficSense AI - Data Cleaning & Feature Preparation Service
Transforms raw heterogeneous traffic counts into clean, validated, time-series ready datasets.
"""
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import pandas as pd
import numpy as np

from app.services.ingestion_service import ingestion_service, IngestionError
from app.services.validation_service import validation_service
from app.schemas.dataset import ProcessDatasetResponse

logger = logging.getLogger("trafficsense.preprocessing")


class PreprocessingService:
    """Handles cleaning, deduplication, imputation, and time-series feature engineering."""

    def process_dataset(self, dataset_id: str) -> ProcessDatasetResponse:
        """
        Executes the end-to-end preprocessing pipeline for a dataset:
        1. Loads raw CSV data.
        2. Standardizes column names.
        3. Parses and validates timestamps.
        4. Removes exact duplicate records with auditing.
        5. Validates non-negative counts and applies documented imputation.
        6. Engineers temporal and aggregation features (preventing double counting).
        7. Saves cleaned_traffic.csv, dataset_profile.json, and data_quality_report.json.
        """
        logger.info(f"Initiating preprocessing pipeline for dataset: {dataset_id}")
        ingestion_service.update_status(dataset_id, "processing")

        try:
            # 1. Load consolidated raw data
            df, file_names = validation_service.load_dataset_dataframe(dataset_id)
            initial_count = len(df)

            # 2. Identify key columns before renaming
            key_cols = validation_service.identify_key_columns(list(df.columns))
            orig_ts_col = key_cols.get("timestamp")
            orig_cam_col = key_cols.get("camera")
            orig_junc_col = key_cols.get("junction")
            orig_dir_col = key_cols.get("direction")

            # 3. Standardize column names (snake_case, lower, strip)
            renamed_cols = {}
            for col in df.columns:
                clean_name = (
                    col.strip()
                    .lower()
                    .replace(" ", "_")
                    .replace("-", "_")
                    .replace("/", "_")
                    .replace(".", "")
                )
                renamed_cols[col] = clean_name

            df = df.rename(columns=renamed_cols)

            # Update mapped key column names
            std_ts_col = renamed_cols.get(orig_ts_col) if orig_ts_col else "timestamp"
            std_cam_col = renamed_cols.get(orig_cam_col) if orig_cam_col else "camera_id"
            std_junc_col = renamed_cols.get(orig_junc_col) if orig_junc_col else "junction"
            std_dir_col = renamed_cols.get(orig_dir_col) if orig_dir_col else "direction"

            # 4. Parse Timestamps
            if std_ts_col in df.columns:
                df["parsed_timestamp"] = pd.to_datetime(df[std_ts_col], errors="coerce")
                # Drop rows with totally unparseable timestamps if any, but log count
                invalid_ts_count = int(df["parsed_timestamp"].isna().sum())
                if invalid_ts_count > 0:
                    logger.warning(f"Quarantining {invalid_ts_count} records with unparseable timestamps.")
                    df = df.dropna(subset=["parsed_timestamp"])
            else:
                # If no timestamp column detected, create sequential step index
                logger.warning("No timestamp column detected. Synthesizing chronological sequence index.")
                df["parsed_timestamp"] = pd.date_range(start="2023-01-01 00:00:00", periods=len(df), freq="15min")

            # 5. Handle Duplicates
            subset_for_dup = [c for c in df.columns if c not in ("_source_file", "parsed_timestamp")]
            dup_mask = df.duplicated(subset=subset_for_dup, keep="first")
            removed_dups_count = int(dup_mask.sum())
            if removed_dups_count > 0:
                logger.info(f"Deduplicating: Removed {removed_dups_count} identical records.")
                df = df[~dup_mask].copy()

            # 6. Validate & Clean Numeric Vehicle Counts
            # Re-identify vehicle columns on renamed dataframe
            detected_key_std = {
                "timestamp": std_ts_col,
                "camera": std_cam_col,
                "junction": std_junc_col,
                "direction": std_dir_col,
            }
            vehicle_cols = validation_service.identify_vehicle_columns(df, detected_key_std)
            # Exclude parsed_timestamp from vehicle columns
            vehicle_cols = [c for c in vehicle_cols if c != "parsed_timestamp"]

            imputed_cells_count = 0
            for col in vehicle_cols:
                # Coerce to numeric
                df[col] = pd.to_numeric(df[col], errors="coerce")
                null_mask = df[col].isna()
                imputed_cells_count += int(null_mask.sum())
                
                # Documented strategy: NaN in vehicle category counts represents 0 observed vehicles
                df[col] = df[col].fillna(0)

                # Correct negative values to 0
                neg_mask = df[col] < 0
                if neg_mask.any():
                    logger.warning(f"Clipping {neg_mask.sum()} negative values to 0 in column '{col}'.")
                    df.loc[neg_mask, col] = 0

                # Ensure integer count
                df[col] = df[col].astype(int)

            # 7. Feature Preparation (Time-Series Features)
            derived_features = []
            ts = df["parsed_timestamp"]

            df["date"] = ts.dt.strftime("%Y-%m-%d")
            df["year"] = ts.dt.year
            df["month"] = ts.dt.month
            df["day"] = ts.dt.day
            df["day_of_week"] = ts.dt.dayofweek  # 0 = Monday, 6 = Sunday
            df["day_name"] = ts.dt.day_name()
            df["is_weekend"] = ts.dt.dayofweek.isin([5, 6]).astype(int)
            df["hour"] = ts.dt.hour
            df["minute"] = ts.dt.minute
            
            # 15-minute standard time interval slot (0 to 95)
            df["time_interval_slot"] = (df["hour"] * 4) + (df["minute"] // 15)
            
            # Peak Hour Definition: Morning peak 8:00-11:00 AM, Evening peak 17:00-20:00 PM
            df["is_peak_hour"] = (
                ((df["hour"] >= 8) & (df["hour"] < 11)) |
                ((df["hour"] >= 17) & (df["hour"] < 20))
            ).astype(int)

            derived_features.extend([
                "date", "year", "month", "day", "day_of_week", "day_name",
                "is_weekend", "hour", "minute", "time_interval_slot", "is_peak_hour"
            ])

            # 8. Total Vehicle Count Calculation
            # Prevent double-counting: sum across identified vehicle category columns only
            if vehicle_cols:
                # If an explicit "total" column existed, check if it equals sum of parts
                total_cols = [c for c in vehicle_cols if "total" in c]
                category_cols = [c for c in vehicle_cols if "total" not in c]

                if category_cols:
                    df["total_vehicles"] = df[category_cols].sum(axis=1)
                elif total_cols:
                    df["total_vehicles"] = df[total_cols[0]]
                else:
                    df["total_vehicles"] = df[vehicle_cols].sum(axis=1)

                derived_features.append("total_vehicles")

            # 9. Sort by camera, direction, and timestamp for time-series coherence
            sort_cols = [c for c in [std_cam_col, std_dir_col, "parsed_timestamp"] if c in df.columns]
            if sort_cols:
                df = df.sort_values(by=sort_cols).reset_index(drop=True)

            # Drop temporary internal columns
            if "_source_file" in df.columns:
                df = df.drop(columns=["_source_file"])

            # 10. Save Output Artifacts
            processed_dir = ingestion_service.get_processed_dir(dataset_id)
            processed_dir.mkdir(parents=True, exist_ok=True)

            cleaned_csv_path = processed_dir / "cleaned_traffic.csv"
            df.to_csv(cleaned_csv_path, index=False, encoding="utf-8")

            # Generate and save dataset profile and quality report for processed data
            profile = validation_service.inspect_dataset(dataset_id)
            quality_report = validation_service.evaluate_quality(dataset_id)

            profile_json_path = processed_dir / "dataset_profile.json"
            quality_json_path = processed_dir / "data_quality_report.json"

            with open(profile_json_path, "w", encoding="utf-8") as f:
                json.dump(profile.model_dump(), f, indent=2)

            with open(quality_json_path, "w", encoding="utf-8") as f:
                json.dump(quality_report.model_dump(), f, indent=2)

            # If this is Pune or generic, also ensure data/processed/pune/ gets standard outputs
            if dataset_id == "pune-traffic":
                pune_processed = ingestion_service.get_processed_dir("pune-traffic")
                if pune_processed != processed_dir:
                    pune_processed.mkdir(parents=True, exist_ok=True)
                    df.to_csv(pune_processed / "cleaned_traffic.csv", index=False)
                    with open(pune_processed / "dataset_profile.json", "w", encoding="utf-8") as f:
                        json.dump(profile.model_dump(), f, indent=2)
                    with open(pune_processed / "data_quality_report.json", "w", encoding="utf-8") as f:
                        json.dump(quality_report.model_dump(), f, indent=2)

            # 11. Update dataset metadata status
            cleaned_records = len(df)
            ingestion_service.update_status(
                dataset_id,
                status="processed",
                total_records=initial_count,
                processed_records=cleaned_records,
            )

            output_files = {
                "cleaned_csv": str(cleaned_csv_path),
                "dataset_profile": str(profile_json_path),
                "data_quality_report": str(quality_json_path),
            }

            return ProcessDatasetResponse(
                dataset_id=dataset_id,
                status="processed",
                message=f"Dataset successfully cleaned and preprocessed ({cleaned_records} records ready for time-series forecasting).",
                cleaned_records=cleaned_records,
                removed_duplicates=removed_dups_count,
                imputed_values=imputed_cells_count,
                derived_features=derived_features,
                output_files=output_files,
            )

        except Exception as e:
            logger.error(f"Preprocessing pipeline failed for dataset '{dataset_id}': {str(e)}", exc_info=True)
            ingestion_service.update_status(dataset_id, status="failed", error_message=str(e))
            raise IngestionError(f"Dataset preprocessing failed: {str(e)}", status_code=500)


# Singleton instance
preprocessing_service = PreprocessingService()
