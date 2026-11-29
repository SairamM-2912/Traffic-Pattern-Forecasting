"""
Unit & Integration Tests for Phase 2 Dataset Services:
Ingestion, ZIP extraction, schema inspection, data quality diagnostics, and time-series feature engineering.
"""
import io
import json
import zipfile
import shutil
from pathlib import Path
import pandas as pd
import pytest

from app.services.ingestion_service import ingestion_service, IngestionError, RAW_DATA_DIR, PROCESSED_DATA_DIR
from app.services.validation_service import validation_service
from app.services.preprocessing_service import preprocessing_service


@pytest.fixture(autouse=True)
def clean_test_data():
    """Ensure clean data directory state before each test."""
    pune_raw = RAW_DATA_DIR / "pune"
    pune_proc = PROCESSED_DATA_DIR / "pune"
    if pune_raw.exists():
        for f in pune_raw.iterdir():
            if f.is_file():
                f.unlink()
    if pune_proc.exists():
        for f in pune_proc.iterdir():
            if f.is_file():
                f.unlink()
    yield
    # Clean up any created ds-* test directories
    for item in RAW_DATA_DIR.iterdir():
        if item.is_dir() and item.name.startswith("ds-"):
            shutil.rmtree(item, ignore_errors=True)
    for item in PROCESSED_DATA_DIR.iterdir():
        if item.is_dir() and item.name.startswith("ds-"):
            shutil.rmtree(item, ignore_errors=True)


@pytest.fixture
def sample_traffic_csv() -> bytes:
    """Creates a sample heterogeneous traffic observations CSV content."""
    data = {
        "Timestamp": [
            "2023-01-01 08:00:00",
            "2023-01-01 08:15:00",
            "2023-01-01 08:30:00",
            "2023-01-01 08:30:00",  # Duplicate row for testing
            "2023-01-01 08:45:00",
            "2023-01-01 09:00:00",
        ],
        "Camera_ID": ["CAM_ALANKAR_01", "CAM_ALANKAR_01", "CAM_ALANKAR_01", "CAM_ALANKAR_01", "CAM_ALANKAR_01", "CAM_ALANKAR_01"],
        "Junction": ["Alankar Chowk", "Alankar Chowk", "Alankar Chowk", "Alankar Chowk", "Alankar Chowk", "Alankar Chowk"],
        "Direction": ["Northbound", "Northbound", "Northbound", "Northbound", "Northbound", "Northbound"],
        "Two_Wheeler": [45, 62, 78, 78, 55, 40],
        "Auto_Rickshaw": [12, 18, 25, 25, 14, 10],
        "Car": [30, 42, 50, 50, 35, 28],
        "Bus": [4, 6, 8, 8, 5, 3],
        "Truck": [2, 1, None, None, 3, 1],  # Missing value for testing
    }
    df = pd.DataFrame(data)
    csv_buf = io.StringIO()
    df.to_csv(csv_buf, index=False)
    return csv_buf.getvalue().encode("utf-8")


@pytest.fixture
def sample_traffic_zip(sample_traffic_csv) -> bytes:
    """Creates an in-memory ZIP archive containing traffic observations."""
    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("pune_traffic_test.csv", sample_traffic_csv)
    return zip_buf.getvalue()


def test_save_upload_csv(sample_traffic_csv):
    """Test saving a single CSV file upload."""
    meta = ingestion_service.save_upload(sample_traffic_csv, "metro_counts.csv")
    assert meta["id"].startswith("ds-")
    assert meta["file_type"] == "csv"
    assert meta["file_count"] == 1
    assert "metro_counts.csv" in meta["raw_files"]


def test_save_upload_zip(sample_traffic_zip):
    """Test saving and safe extraction of a ZIP archive."""
    meta = ingestion_service.save_upload(sample_traffic_zip, "pune_traffic.zip")
    assert meta["id"] == "pune-traffic"
    assert meta["file_type"] == "zip"
    assert meta["file_count"] >= 1
    assert "pune_traffic_test.csv" in meta["raw_files"]


def test_zip_path_traversal_prevention():
    """Verify security prevention against Zip Slip vulnerabilities."""
    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w") as zf:
        zf.writestr("../../malicious.csv", "timestamp,camera\n2023-01-01,CAM1")
    
    with pytest.raises(IngestionError) as exc_info:
        ingestion_service.save_upload(zip_buf.getvalue(), "exploit.zip")
    assert "Path traversal detected" in str(exc_info.value)


def test_dataset_profiling(sample_traffic_zip):
    """Verify automated schema inspection, timestamp parsing, and camera coverage."""
    meta = ingestion_service.save_upload(sample_traffic_zip, "pune_traffic.zip")
    dataset_id = meta["id"]

    profile = validation_service.inspect_dataset(dataset_id)
    assert profile.dataset_id == dataset_id
    assert profile.total_records == 6
    assert len(profile.columns) == 9
    assert "CAM_ALANKAR_01" in profile.detected_cameras
    assert "Alankar Chowk" in profile.detected_junctions
    assert profile.timestamp_info.detected_column == "Timestamp"
    assert profile.timestamp_info.min_timestamp is not None


def test_data_quality_report(sample_traffic_zip):
    """Verify missing-value, duplicate, and quality scoring."""
    meta = ingestion_service.save_upload(sample_traffic_zip, "pune_traffic.zip")
    dataset_id = meta["id"]

    report = validation_service.evaluate_quality(dataset_id)
    assert report.total_records == 6
    assert report.duplicate_record_count == 1  # 1 duplicate row
    assert report.missing_value_summary["Truck"]["count"] == 2  # 2 missing in Truck column
    assert report.overall_health_score > 80.0
    assert len(report.recommendations) > 0


def test_preprocessing_pipeline(sample_traffic_zip):
    """Verify cleaning, deduplication, imputation, and derived time-series features."""
    meta = ingestion_service.save_upload(sample_traffic_zip, "pune_traffic.zip")
    dataset_id = meta["id"]

    result = preprocessing_service.process_dataset(dataset_id)
    assert result.status == "processed"
    assert result.cleaned_records == 5  # 6 initial - 1 duplicate = 5
    assert result.removed_duplicates == 1
    assert result.imputed_values == 1  # 1 null remaining after deduplicating the redundant row
    assert "total_vehicles" in result.derived_features
    assert "is_peak_hour" in result.derived_features
    assert "day_of_week" in result.derived_features

    # Verify output files exist
    assert Path(result.output_files["cleaned_csv"]).exists()
    assert Path(result.output_files["dataset_profile"]).exists()
    assert Path(result.output_files["data_quality_report"]).exists()

    # Verify cleaned data content
    cleaned_df = pd.read_csv(result.output_files["cleaned_csv"])
    assert len(cleaned_df) == 5
    assert cleaned_df["truck"].isna().sum() == 0  # Imputed to 0
    assert (cleaned_df["total_vehicles"] > 0).all()
