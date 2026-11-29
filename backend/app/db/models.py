"""
TrafficSense AI - SQLAlchemy Database Models
Defines relational schemas for datasets, model registry artifacts,
forecast historical projections, and smart alert records.
"""
from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    Boolean,
    DateTime,
    Text,
    JSON,
    Index,
)
from app.db.base import Base


class DatasetMetadataRecord(Base):
    """Stores dataset profiles, raw source paths, and data quality records."""
    __tablename__ = "datasets_metadata"

    id = Column(String(64), primary_key=True, index=True)
    name = Column(String(128), nullable=False)
    description = Column(Text, nullable=True)
    format = Column(String(32), default="csv")
    file_path = Column(String(256), nullable=True)
    total_records = Column(Integer, default=0)
    total_columns = Column(Integer, default=0)
    junctions_count = Column(Integer, default=0)
    is_processed = Column(Boolean, default=True)
    profile_data = Column(JSON, nullable=True)
    quality_report = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class MLModelRecord(Base):
    """Stores ML model metadata, parameters, holdout validation scores, and status."""
    __tablename__ = "ml_models_registry"

    id = Column(Integer, primary_key=True, autoincrement=True)
    model_id = Column(String(128), unique=True, nullable=False, index=True)
    model_type = Column(String(64), nullable=False, index=True)
    junction = Column(String(128), nullable=False, default="Alankar Chowk")
    camera_id = Column(String(64), nullable=False, default="CAM_ALANKAR_01")
    direction = Column(String(64), nullable=False, default="Northbound")
    is_best = Column(Boolean, default=False)
    test_mae = Column(Float, nullable=True)
    test_rmse = Column(Float, nullable=True)
    test_wape = Column(Float, nullable=True)
    test_r2 = Column(Float, nullable=True)
    train_duration_s = Column(Float, nullable=True)
    supported_horizons = Column(JSON, nullable=True)
    parameters = Column(JSON, nullable=True)
    test_metrics = Column(JSON, nullable=True)
    registered_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ForecastHistoryRecord(Base):
    """Audit log of generated traffic forecasts."""
    __tablename__ = "forecast_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    junction = Column(String(128), nullable=False, index=True)
    camera_id = Column(String(64), nullable=False)
    direction = Column(String(64), nullable=False)
    horizon = Column(String(32), nullable=False, index=True)
    model_used = Column(String(128), nullable=False)
    model_type = Column(String(64), nullable=False)
    last_observed_value = Column(Float, nullable=True)
    predicted_volume = Column(Float, nullable=False)
    peak_volume = Column(Float, nullable=False)
    interval_minutes = Column(Integer, default=15)
    forecast_values = Column(JSON, nullable=True)
    forecast_timestamps = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    __table_args__ = (
        Index("idx_forecast_junction_horizon", "junction", "horizon"),
    )


class SmartAlertRecord(Base):
    """Stores generated traffic incident alerts, evidence, and operator status."""
    __tablename__ = "smart_alerts_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    alert_id = Column(String(128), unique=True, nullable=False, index=True)
    junction = Column(String(128), nullable=False, index=True)
    camera_id = Column(String(64), nullable=False)
    direction = Column(String(64), nullable=False)
    category = Column(String(128), nullable=False, index=True)
    severity = Column(String(32), nullable=False, index=True)  # INFO, WARNING, CRITICAL
    status = Column(String(32), nullable=False, default="active", index=True)  # active, acknowledged, resolved
    reason = Column(Text, nullable=False)
    supporting_volume = Column(Float, nullable=False)
    threshold_value = Column(Float, nullable=False)
    model_used = Column(String(128), nullable=False)
    expected_start = Column(String(64), nullable=True)
    expected_duration_minutes = Column(Integer, nullable=True)
    detected_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    acknowledged_at = Column(DateTime, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)

    __table_args__ = (
        Index("idx_alerts_junction_status", "junction", "status"),
    )
