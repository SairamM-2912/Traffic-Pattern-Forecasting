"""
TrafficSense AI - Database CRUD Operations
Transactional helpers for datasets, models, forecasts, and smart alerts.
"""
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.db.models import (
    DatasetMetadataRecord,
    MLModelRecord,
    ForecastHistoryRecord,
    SmartAlertRecord,
)


# Datasets CRUD
def get_dataset(db: Session, dataset_id: str) -> Optional[DatasetMetadataRecord]:
    return db.query(DatasetMetadataRecord).filter(DatasetMetadataRecord.id == dataset_id).first()


def list_datasets(db: Session) -> List[DatasetMetadataRecord]:
    return db.query(DatasetMetadataRecord).all()


def upsert_dataset(db: Session, dataset_id: str, name: str, **kwargs) -> DatasetMetadataRecord:
    rec = get_dataset(db, dataset_id)
    if not rec:
        rec = DatasetMetadataRecord(id=dataset_id, name=name, **kwargs)
        db.add(rec)
    else:
        for k, v in kwargs.items():
            setattr(rec, k, v)
    db.commit()
    db.refresh(rec)
    return rec


# Models CRUD
def list_ml_models(db: Session) -> List[MLModelRecord]:
    return db.query(MLModelRecord).order_by(MLModelRecord.test_mae.asc()).all()


def get_ml_model(db: Session, model_id: str) -> Optional[MLModelRecord]:
    return db.query(MLModelRecord).filter(MLModelRecord.model_id == model_id).first()


# Forecast History CRUD
def log_forecast_prediction(
    db: Session,
    junction: str,
    camera_id: str,
    direction: str,
    horizon: str,
    model_used: str,
    model_type: str,
    predicted_volume: float,
    peak_volume: float,
    interval_minutes: int = 15,
    forecast_values: Optional[List[float]] = None,
    forecast_timestamps: Optional[List[str]] = None,
    last_observed_value: Optional[float] = None,
) -> ForecastHistoryRecord:
    rec = ForecastHistoryRecord(
        junction=junction,
        camera_id=camera_id,
        direction=direction,
        horizon=horizon,
        model_used=model_used,
        model_type=model_type,
        last_observed_value=last_observed_value,
        predicted_volume=predicted_volume,
        peak_volume=peak_volume,
        interval_minutes=interval_minutes,
        forecast_values=forecast_values,
        forecast_timestamps=forecast_timestamps,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec


# Smart Alerts CRUD
def get_alerts_from_db(
    db: Session,
    junction: Optional[str] = None,
    severity: Optional[str] = None,
    status: Optional[str] = None,
    category: Optional[str] = None,
) -> List[SmartAlertRecord]:
    q = db.query(SmartAlertRecord)
    if junction:
        q = q.filter(SmartAlertRecord.junction.ilike(f"%{junction}%"))
    if severity:
        q = q.filter(SmartAlertRecord.severity == severity.upper())
    if status:
        q = q.filter(SmartAlertRecord.status == status.lower())
    if category:
        q = q.filter(SmartAlertRecord.category.ilike(f"%{category}%"))
    return q.order_by(SmartAlertRecord.detected_at.desc()).all()


def upsert_alert(db: Session, alert_dict: Dict[str, Any]) -> SmartAlertRecord:
    aid = alert_dict["alert_id"]
    rec = db.query(SmartAlertRecord).filter(SmartAlertRecord.alert_id == aid).first()
    if not rec:
        rec = SmartAlertRecord(
            alert_id=aid,
            junction=alert_dict.get("junction", "Alankar Chowk"),
            camera_id=alert_dict.get("camera_id", "CAM_ALANKAR_01"),
            direction=alert_dict.get("direction", "Northbound"),
            category=alert_dict.get("category", "Congestion Warning"),
            severity=alert_dict.get("severity", "WARNING"),
            status=alert_dict.get("status", "active"),
            reason=alert_dict.get("reason", "Threshold breach"),
            supporting_volume=float(alert_dict.get("supporting_volume", 0.0)),
            threshold_value=float(alert_dict.get("threshold_value", 0.0)),
            model_used=alert_dict.get("model_used", "xgboost"),
            expected_start=alert_dict.get("expected_start"),
            expected_duration_minutes=alert_dict.get("expected_duration_minutes"),
            notes=alert_dict.get("notes"),
        )
        db.add(rec)
    else:
        rec.status = alert_dict.get("status", rec.status)
        if alert_dict.get("acknowledged_at"):
            rec.acknowledged_at = datetime.fromisoformat(alert_dict["acknowledged_at"].replace("Z", "+00:00"))
        if alert_dict.get("resolved_at"):
            rec.resolved_at = datetime.fromisoformat(alert_dict["resolved_at"].replace("Z", "+00:00"))
        if alert_dict.get("notes"):
            rec.notes = alert_dict["notes"]
    db.commit()
    db.refresh(rec)
    return rec
