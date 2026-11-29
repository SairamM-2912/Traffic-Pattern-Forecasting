"""
FastAPI Endpoints for Dataset Ingestion, Profiling, Quality Diagnostics, and Preprocessing.
"""
import math
import logging
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Query, HTTPException, status
from fastapi.responses import FileResponse

from app.schemas.dataset import (
    DatasetListResponse,
    DatasetMetadata,
    DatasetProfile,
    DataQualityReport,
    DatasetPreview,
    ProcessDatasetResponse,
)
from app.services.ingestion_service import ingestion_service, IngestionError
from app.services.validation_service import validation_service
from app.services.preprocessing_service import preprocessing_service

logger = logging.getLogger("trafficsense.api.datasets")
router = APIRouter()


@router.get("/status", tags=["Dataset Management"], summary="Status of dataset ingestion pipeline")
def get_datasets_status():
    """Status endpoint for spatial & temporal traffic dataset management."""
    datasets_raw = ingestion_service.list_datasets()
    return {
        "status": "ready",
        "description": "Dataset storage and validation pipeline active.",
        "loaded_datasets": [d["name"] for d in datasets_raw if d.get("status") in ("ready", "processed")],
        "total_datasets": len(datasets_raw),
    }


@router.get("", response_model=DatasetListResponse, summary="List all indexed datasets")
def list_datasets() -> DatasetListResponse:
    """Lists all raw and processed datasets registered in the system."""
    datasets_raw = ingestion_service.list_datasets()
    datasets = [DatasetMetadata(**d) for d in datasets_raw]
    return DatasetListResponse(datasets=datasets, total=len(datasets))


@router.post(
    "/upload",
    response_model=DatasetMetadata,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a traffic dataset (CSV or ZIP)",
)
async def upload_dataset(file: UploadFile = File(...)) -> DatasetMetadata:
    """
    Upload a traffic count dataset in CSV or ZIP format.
    Safely extracts ZIP archives, validates schemas, and indexes metadata.
    """
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file uploaded.")

    content = await file.read()
    try:
        metadata_dict = ingestion_service.save_upload(content, file.filename)
        return DatasetMetadata(**metadata_dict)
    except IngestionError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Upload error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")


@router.get(
    "/{dataset_id}/profile",
    response_model=DatasetProfile,
    summary="Get automated dataset profile",
)
def get_dataset_profile(dataset_id: str) -> DatasetProfile:
    """
    Inspects dataset and generates comprehensive profile:
    file count, columns, data types, timestamps, camera IDs, junctions, directions.
    """
    try:
        return validation_service.inspect_dataset(dataset_id)
    except IngestionError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Profiling error for {dataset_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate profile: {str(e)}")


@router.get(
    "/{dataset_id}/quality",
    response_model=DataQualityReport,
    summary="Get data quality and integrity report",
)
def get_data_quality(dataset_id: str) -> DataQualityReport:
    """
    Evaluates dataset quality:
    missing values, duplicate records, invalid values, timestamp gaps, health score.
    """
    try:
        return validation_service.evaluate_quality(dataset_id)
    except IngestionError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Quality evaluation error for {dataset_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to evaluate quality: {str(e)}")


@router.post(
    "/{dataset_id}/process",
    response_model=ProcessDatasetResponse,
    summary="Trigger dataset cleaning and time-series feature engineering",
)
def process_dataset(dataset_id: str) -> ProcessDatasetResponse:
    """
    Executes cleaning pipeline:
    timestamp parsing, deduplication, documented imputation, non-negative validation,
    time-series feature derivation (hour, day, peak-hour, total vehicles).
    """
    try:
        return preprocessing_service.process_dataset(dataset_id)
    except IngestionError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Processing error for {dataset_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Preprocessing failed: {str(e)}")


@router.get(
    "/{dataset_id}/preview",
    response_model=DatasetPreview,
    summary="Get paginated dataset preview with optional search",
)
def get_dataset_preview(
    dataset_id: str,
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(50, ge=1, le=500, description="Page size"),
    search: Optional[str] = Query(None, description="Search keyword across records"),
) -> DatasetPreview:
    """
    Returns paginated rows and column types.
    Serves cleaned dataset if available; otherwise falls back to raw data.
    """
    try:
        # Check if processed cleaned file exists
        processed_csv = ingestion_service.get_processed_dir(dataset_id) / "cleaned_traffic.csv"
        if processed_csv.exists():
            df = validation_service.read_csv_safely(processed_csv)
        else:
            df, _ = validation_service.load_dataset_dataframe(dataset_id)

        # Apply search filter if provided
        if search:
            search_lower = search.lower()
            mask = df.astype(str).apply(lambda row: row.str.lower().str.contains(search_lower, regex=False).any(), axis=1)
            df = df[mask]

        total_rows = len(df)
        total_pages = max(1, math.ceil(total_rows / limit))
        page_clamped = min(page, total_pages)

        start_idx = (page_clamped - 1) * limit
        end_idx = start_idx + limit
        paginated_df = df.iloc[start_idx:end_idx]

        # Convert NaN and Inf to None for clean JSON serialization
        clean_records = paginated_df.replace({float("nan"): None, float("inf"): None, float("-inf"): None}).to_dict(orient="records")
        data_types = {col: str(dtype) for col, dtype in df.dtypes.items() if col != "_source_file"}

        return DatasetPreview(
            dataset_id=dataset_id,
            total_rows=total_rows,
            page=page_clamped,
            page_size=limit,
            total_pages=total_pages,
            columns=[c for c in df.columns if c != "_source_file"],
            data_types=data_types,
            rows=clean_records,
        )
    except IngestionError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Preview error for {dataset_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate preview: {str(e)}")


@router.get(
    "/{dataset_id}/download",
    summary="Download cleaned dataset CSV",
)
def download_cleaned_dataset(dataset_id: str):
    """Downloads the cleaned and preprocessed traffic CSV file."""
    processed_csv = ingestion_service.get_processed_dir(dataset_id) / "cleaned_traffic.csv"
    if not processed_csv.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cleaned dataset for '{dataset_id}' not found. Please trigger dataset processing first.",
        )

    return FileResponse(
        path=processed_csv,
        media_type="text/csv",
        filename=f"{dataset_id}_cleaned_traffic.csv",
    )
