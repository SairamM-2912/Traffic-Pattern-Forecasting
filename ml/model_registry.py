"""
TrafficSense AI – Model Registry & Storage
===========================================
Manages model serialization, versioning, and manifest files.
Never exposes filesystem paths in public API responses.
"""
from __future__ import annotations

import json
import logging
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib

logger = logging.getLogger("trafficsense.ml.registry")

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
ML_DIR = WORKSPACE_ROOT / "ml"
SAVED_MODELS_DIR = ML_DIR / "saved_models"
REPORTS_DIR = ML_DIR / "reports"
MANIFEST_PATH = ML_DIR / "model_manifest.json"

MODEL_TYPES = ["baseline", "arima", "xgboost", "lightgbm"]


class ModelRegistry:
    """Central registry for ML model artifacts and version history."""

    def __init__(self):
        SAVED_MODELS_DIR.mkdir(parents=True, exist_ok=True)
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        for mtype in MODEL_TYPES:
            (SAVED_MODELS_DIR / mtype).mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------ #
    # Saving                                                               #
    # ------------------------------------------------------------------ #
    def save_model(
        self,
        model_obj: Any,
        model_type: str,
        model_id: str,
        metadata: Dict,
    ) -> str:
        """Save a model artifact (joblib) and register it."""
        type_dir = SAVED_MODELS_DIR / model_type
        type_dir.mkdir(parents=True, exist_ok=True)
        artifact_path = type_dir / f"{model_id}.joblib"
        joblib.dump(model_obj, artifact_path)
        self._register(model_id, model_type, str(artifact_path), metadata)
        logger.info("Saved model %s (%s) to %s", model_id, model_type, artifact_path.name)
        return model_id

    def save_json_model(
        self,
        data: Dict,
        model_type: str,
        model_id: str,
        metadata: Dict,
    ) -> str:
        """Save a JSON-serialisable model (e.g. ARIMA params, baseline stats)."""
        type_dir = SAVED_MODELS_DIR / model_type
        type_dir.mkdir(parents=True, exist_ok=True)
        artifact_path = type_dir / f"{model_id}.json"
        artifact_path.write_text(json.dumps(data, indent=2, default=str))
        self._register(model_id, model_type, str(artifact_path), metadata)
        logger.info("Saved JSON model %s (%s)", model_id, model_type)
        return model_id

    # ------------------------------------------------------------------ #
    # Loading                                                              #
    # ------------------------------------------------------------------ #
    def load_model(self, model_id: str) -> Any:
        entry = self._get_entry(model_id)
        if not entry:
            raise FileNotFoundError(f"Model {model_id!r} not found in registry.")
        p = Path(entry["artifact_path"])
        if p.suffix == ".json":
            return json.loads(p.read_text())
        return joblib.load(p)

    def load_model_metadata(self, model_id: str) -> Optional[Dict]:
        return self._get_entry(model_id)

    # ------------------------------------------------------------------ #
    # Listing                                                              #
    # ------------------------------------------------------------------ #
    def list_models(self) -> List[Dict]:
        manifest = self._read_manifest()
        return [self._sanitize(e) for e in manifest.get("models", [])]

    def get_best_model(self, model_type: Optional[str] = None) -> Optional[Dict]:
        """Return the model with lowest MAE on the test set."""
        manifest = self._read_manifest()
        candidates = manifest.get("models", [])
        if model_type:
            candidates = [m for m in candidates if m.get("model_type") == model_type]
        valid = [
            m for m in candidates
            if isinstance(m.get("test_metrics", {}).get("mae"), float)
        ]
        if not valid:
            return None
        best = min(valid, key=lambda m: m["test_metrics"]["mae"])
        return self._sanitize(best)

    # ------------------------------------------------------------------ #
    # Internal                                                             #
    # ------------------------------------------------------------------ #
    def _register(self, model_id: str, model_type: str, artifact_path: str, metadata: Dict):
        manifest = self._read_manifest()
        # Remove old entry if exists
        manifest["models"] = [m for m in manifest.get("models", []) if m["model_id"] != model_id]
        entry = {
            "model_id": model_id,
            "model_type": model_type,
            "artifact_path": artifact_path,
            "registered_at": datetime.now(timezone.utc).isoformat(),
            **metadata,
        }
        manifest.setdefault("models", []).append(entry)
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, default=str))

    def _get_entry(self, model_id: str) -> Optional[Dict]:
        manifest = self._read_manifest()
        for m in manifest.get("models", []):
            if m["model_id"] == model_id:
                return m
        return None

    def _read_manifest(self) -> Dict:
        if MANIFEST_PATH.exists():
            try:
                return json.loads(MANIFEST_PATH.read_text())
            except Exception:
                pass
        return {"models": [], "last_updated": datetime.now(timezone.utc).isoformat()}

    def _sanitize(self, entry: Dict) -> Dict:
        """Remove internal filesystem paths before returning to API."""
        safe = {k: v for k, v in entry.items() if k != "artifact_path"}
        return safe


# Singleton
model_registry = ModelRegistry()
