"""
TrafficSense AI - Ingestion Service
Manages dataset storage, safe ZIP extraction, file format validation, and metadata registry.
"""
import os
import shutil
import zipfile
import json
import uuid
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Optional, Tuple

logger = logging.getLogger("trafficsense.ingestion")

# Base data directories
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DATA_DIR = WORKSPACE_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
UPLOADS_DIR = DATA_DIR / "uploads"

# Allowed extensions
ALLOWED_EXTENSIONS = {".csv", ".zip"}
MAX_FILE_SIZE_BYTES = 250 * 1024 * 1024  # 250 MB


class IngestionError(Exception):
    """Custom error for dataset ingestion failures."""
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class IngestionService:
    def __init__(self):
        self._ensure_directories()

    def _ensure_directories(self):
        RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
        PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
        UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
        (RAW_DATA_DIR / "pune").mkdir(parents=True, exist_ok=True)
        (PROCESSED_DATA_DIR / "pune").mkdir(parents=True, exist_ok=True)

    def get_dataset_dir(self, dataset_id: str) -> Path:
        """Get the raw dataset storage directory."""
        if dataset_id == "pune-traffic":
            return RAW_DATA_DIR / "pune"
        return RAW_DATA_DIR / dataset_id

    def get_processed_dir(self, dataset_id: str) -> Path:
        """Get the processed data storage directory."""
        if dataset_id == "pune-traffic":
            return PROCESSED_DATA_DIR / "pune"
        return PROCESSED_DATA_DIR / dataset_id

    def get_metadata_path(self, dataset_id: str) -> Path:
        """Path to dataset metadata JSON file."""
        return self.get_dataset_dir(dataset_id) / "metadata.json"

    def list_datasets(self) -> List[Dict]:
        """
        List all registered datasets, scanning raw storage and metadata files.
        """
        datasets = []
        self._ensure_directories()

        # 1. Check canonical Pune dataset directory
        pune_dir = RAW_DATA_DIR / "pune"
        pune_meta = self._get_or_create_pune_metadata(pune_dir)
        datasets.append(pune_meta)

        # 2. Check other datasets in raw directory
        for item in RAW_DATA_DIR.iterdir():
            if item.is_dir() and item.name != "pune":
                meta_file = item / "metadata.json"
                if meta_file.exists():
                    try:
                        with open(meta_file, "r", encoding="utf-8") as f:
                            meta = json.load(f)
                            datasets.append(meta)
                    except Exception as e:
                        logger.warning(f"Failed to read metadata for {item.name}: {e}")

        return datasets

    def _get_or_create_pune_metadata(self, pune_dir: Path) -> Dict:
        """Inspects data/raw/pune/ and returns live metadata."""
        meta_file = pune_dir / "metadata.json"
        
        # Check files present in data/raw/pune/
        csv_files = list(pune_dir.glob("*.csv"))
        zip_files = list(pune_dir.glob("*.zip"))
        all_raw_files = [f.name for f in pune_dir.iterdir() if f.is_file() and f.name != "metadata.json"]

        has_data = len(csv_files) > 0 or len(zip_files) > 0
        total_size = sum(f.stat().st_size for f in pune_dir.iterdir() if f.is_file())

        status = "ready" if len(csv_files) > 0 else ("uploaded" if len(zip_files) > 0 else "pending_upload")
        
        # If processed files already exist
        processed_file = PROCESSED_DATA_DIR / "pune" / "cleaned_traffic.csv"
        if processed_file.exists():
            status = "processed"

        metadata = {
            "id": "pune-traffic",
            "name": "Pune Heterogeneous Traffic Count Dataset",
            "source": "Pune Metropolitan (Alankar, Jehangir, RTO Chowk)",
            "filename": "traffic.zip" if len(zip_files) > 0 else (csv_files[0].name if csv_files else "traffic.zip"),
            "file_type": "zip" if len(zip_files) > 0 else "csv",
            "file_size_bytes": total_size,
            "upload_timestamp": datetime.now(timezone.utc).isoformat(),
            "status": status,
            "file_count": len(csv_files) if csv_files else (len(zip_files) if zip_files else 0),
            "raw_files": all_raw_files,
            "total_records": None,
            "processed_records": None,
            "processed_file_path": str(processed_file) if processed_file.exists() else None,
            "error_message": None if has_data else "Raw dataset files (traffic.zip or CSVs) pending upload in data/raw/pune/.",
        }

        # If metadata file exists, preserve original upload_timestamp & records if valid
        if meta_file.exists():
            try:
                with open(meta_file, "r", encoding="utf-8") as f:
                    existing = json.load(f)
                    metadata["upload_timestamp"] = existing.get("upload_timestamp", metadata["upload_timestamp"])
                    if existing.get("total_records"):
                        metadata["total_records"] = existing.get("total_records")
                    if existing.get("processed_records"):
                        metadata["processed_records"] = existing.get("processed_records")
                    if existing.get("status") in ("processed", "processing"):
                        metadata["status"] = existing.get("status")
            except Exception:
                pass

        # Write or update metadata
        try:
            with open(meta_file, "w", encoding="utf-8") as f:
                json.dump(metadata, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving Pune metadata: {e}")

        return metadata

    def get_dataset(self, dataset_id: str) -> Dict:
        """Retrieve dataset metadata by ID."""
        for ds in self.list_datasets():
            if ds["id"] == dataset_id:
                return ds
        raise IngestionError(f"Dataset '{dataset_id}' not found.", status_code=404)

    def save_upload(self, file_content: bytes, filename: str) -> Dict:
        """
        Safely saves an uploaded file (CSV or ZIP), extracts if ZIP, and indexes metadata.
        """
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise IngestionError(
                f"Unsupported file format '{ext}'. Allowed formats: {', '.join(ALLOWED_EXTENSIONS)}",
                status_code=400,
            )

        if len(file_content) > MAX_FILE_SIZE_BYTES:
            raise IngestionError(
                f"File size exceeds maximum threshold of {MAX_FILE_SIZE_BYTES // (1024*1024)}MB.",
                status_code=413,
            )

        if len(file_content) == 0:
            raise IngestionError("Uploaded file is empty.", status_code=400)

        # Check if Pune specific or general upload
        is_pune = "pune" in filename.lower() or filename.lower() == "traffic.zip"
        dataset_id = "pune-traffic" if is_pune else f"ds-{uuid.uuid4().hex[:8]}"
        target_dir = self.get_dataset_dir(dataset_id)
        target_dir.mkdir(parents=True, exist_ok=True)

        # Save original file
        raw_filepath = target_dir / filename
        with open(raw_filepath, "wb") as f:
            f.write(file_content)

        extracted_files: List[str] = []

        # Safe ZIP extraction
        if ext == ".zip":
            extracted_files = self._safe_extract_zip(raw_filepath, target_dir)
        else:
            extracted_files = [filename]

        csv_files = [f for f in extracted_files if f.lower().endswith(".csv")]
        if not csv_files:
            # Check if directory now contains any CSV
            csv_files = [f.name for f in target_dir.glob("*.csv")]

        if not csv_files:
            raise IngestionError(
                "No CSV files found in the uploaded package. Traffic observation data must be in CSV format.",
                status_code=400,
            )

        metadata = {
            "id": dataset_id,
            "name": "Pune Heterogeneous Traffic Count Dataset" if is_pune else Path(filename).stem.replace("_", " ").title(),
            "source": "Pune Metropolitan (Alankar, Jehangir, RTO Chowk)" if is_pune else "User Upload",
            "filename": filename,
            "file_type": ext.lstrip("."),
            "file_size_bytes": len(file_content),
            "upload_timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "uploaded",
            "file_count": len(csv_files),
            "raw_files": [f.name for f in target_dir.iterdir() if f.is_file() and f.name != "metadata.json"],
            "total_records": None,
            "processed_records": None,
            "error_message": None,
        }

        meta_path = target_dir / "metadata.json"
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

        return metadata

    def _safe_extract_zip(self, zip_path: Path, extract_to: Path) -> List[str]:
        """
        Safely extracts ZIP file with Zip Slip (path traversal) vulnerability prevention.
        """
        extracted = []
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                # Test zip integrity
                bad_file = zf.testzip()
                if bad_file:
                    raise IngestionError(f"Corrupted ZIP archive detected at: {bad_file}", status_code=400)

                target_dir_resolved = extract_to.resolve()

                for member in zf.infolist():
                    # Check path traversal
                    member_path = (extract_to / member.filename).resolve()
                    if not str(member_path).startswith(str(target_dir_resolved)):
                        raise IngestionError(
                            f"Security Violation: Path traversal detected in archive member: {member.filename}",
                            status_code=400,
                        )

                    # Extract file (skip macOS metadata like __MACOSX)
                    if not member.is_dir() and not member.filename.startswith("__MACOSX"):
                        # Extract directly into target directory or flatten if nested
                        clean_filename = Path(member.filename).name
                        dest = extract_to / clean_filename
                        with zf.open(member) as source, open(dest, "wb") as target:
                            shutil.copyfileobj(source, target)
                        extracted.append(clean_filename)

        except zipfile.BadZipFile as e:
            raise IngestionError(f"Invalid or corrupted ZIP file: {str(e)}", status_code=400)
        except Exception as e:
            if isinstance(e, IngestionError):
                raise
            raise IngestionError(f"Failed to extract ZIP archive: {str(e)}", status_code=400)

        return extracted

    def get_csv_files(self, dataset_id: str) -> List[Path]:
        """Retrieve all CSV files belonging to a dataset."""
        dataset_dir = self.get_dataset_dir(dataset_id)
        if not dataset_dir.exists():
            raise IngestionError(f"Dataset directory '{dataset_id}' does not exist.", status_code=404)

        # Check if there's a zip that needs extracting
        csv_files = list(dataset_dir.glob("*.csv"))
        if not csv_files:
            zip_files = list(dataset_dir.glob("*.zip"))
            if zip_files:
                self._safe_extract_zip(zip_files[0], dataset_dir)
                csv_files = list(dataset_dir.glob("*.csv"))

        # Exclude metadata / reports if any were saved as csv
        csv_files = [f for f in csv_files if not f.name.startswith("metadata")]
        return csv_files

    def update_status(self, dataset_id: str, status: str, total_records: Optional[int] = None, processed_records: Optional[int] = None, error_message: Optional[str] = None):
        """Update dataset processing status in metadata.json."""
        meta_path = self.get_metadata_path(dataset_id)
        if not meta_path.exists():
            return

        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            meta["status"] = status
            if total_records is not None:
                meta["total_records"] = total_records
            if processed_records is not None:
                meta["processed_records"] = processed_records
            if error_message is not None:
                meta["error_message"] = error_message
            if status == "processed":
                meta["processed_file_path"] = str(self.get_processed_dir(dataset_id) / "cleaned_traffic.csv")

            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to update metadata status for {dataset_id}: {e}")


# Singleton instance
ingestion_service = IngestionService()
