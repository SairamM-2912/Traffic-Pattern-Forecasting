"""
TrafficSense AI - Database Initialization & Seed Synchronization
Creates relational schemas and syncs existing filesystem metadata into database tables.
"""
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy.orm import Session
from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.db.models import (
    DatasetMetadataRecord,
    MLModelRecord,
    SmartAlertRecord,
)

logger = logging.getLogger("trafficsense.db.init")

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent.parent


def init_db() -> None:
    """Creates database tables and synchronizes existing records."""
    # 1. Create tables if not existing
    Base.metadata.create_all(bind=engine)
    logger.info("Database schemas verified and synchronized.")

    db: Session = SessionLocal()
    try:
        # 2. Seed Pune Dataset Metadata if available
        profile_path = WORKSPACE_ROOT / "data" / "processed" / "pune" / "dataset_profile.json"
        quality_path = WORKSPACE_ROOT / "data" / "processed" / "pune" / "data_quality_report.json"
        if profile_path.exists():
            existing_ds = db.query(DatasetMetadataRecord).filter_by(id="pune-traffic").first()
            if not existing_ds:
                prof_data = json.loads(profile_path.read_text(encoding="utf-8"))
                qual_data = json.loads(quality_path.read_text(encoding="utf-8")) if quality_path.exists() else None
                rec = DatasetMetadataRecord(
                    id="pune-traffic",
                    name="Pune Heterogeneous Traffic Count Dataset",
                    description="Real-world Pune traffic observations across Alankar, Jehangir, and RTO Chowk corridors.",
                    format="csv",
                    file_path=str(WORKSPACE_ROOT / "data" / "processed" / "pune" / "cleaned_traffic.csv"),
                    total_records=prof_data.get("total_records", 5),
                    total_columns=len(prof_data.get("columns", [])),
                    junctions_count=len(prof_data.get("junctions", [])),
                    is_processed=True,
                    profile_data=prof_data,
                    quality_report=qual_data,
                )
                db.add(rec)
                db.commit()
                logger.info("Synchronized pune-traffic dataset record into database.")

        # 3. Seed ML Model Registry from model_manifest.json
        manifest_path = WORKSPACE_ROOT / "ml" / "model_manifest.json"
        if manifest_path.exists():
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            for m in manifest.get("models", []):
                m_id = m.get("model_id")
                if not m_id:
                    continue
                existing_m = db.query(MLModelRecord).filter_by(model_id=m_id).first()
                test_m = m.get("test_metrics") or {}
                if not existing_m:
                    m_rec = MLModelRecord(
                        model_id=m_id,
                        model_type=m.get("model_type", "xgboost"),
                        junction=m.get("junction", "Alankar Chowk"),
                        camera_id=m.get("camera_id", "CAM_ALANKAR_01"),
                        direction=m.get("direction", "Northbound"),
                        is_best=bool(m.get("is_best", False)),
                        test_mae=test_m.get("mae"),
                        test_rmse=test_m.get("rmse"),
                        test_wape=test_m.get("wape"),
                        test_r2=test_m.get("r2"),
                        train_duration_s=m.get("train_duration_s"),
                        supported_horizons=m.get("supported_horizons", ["15m", "30m", "1h", "24h"]),
                        parameters=m.get("parameters"),
                        test_metrics=test_m,
                    )
                    db.add(m_rec)
            db.commit()

        # 4. Seed Alerts from data/alerts/alerts.json
        alerts_path = WORKSPACE_ROOT / "data" / "alerts" / "alerts.json"
        if alerts_path.exists():
            raw_alerts = json.loads(alerts_path.read_text(encoding="utf-8"))
            alerts_list = raw_alerts if isinstance(raw_alerts, list) else raw_alerts.get("alerts", [])
            for a in alerts_list:
                aid = a.get("alert_id")
                if not aid:
                    continue
                existing_a = db.query(SmartAlertRecord).filter_by(alert_id=aid).first()
                if not existing_a:
                    alert_rec = SmartAlertRecord(
                        alert_id=aid,
                        junction=a.get("junction", "Alankar Chowk"),
                        camera_id=a.get("camera_id", "CAM_ALANKAR_01"),
                        direction=a.get("direction", "Northbound"),
                        category=a.get("category", "Congestion Warning"),
                        severity=a.get("severity", "WARNING"),
                        status=a.get("status", "active"),
                        reason=a.get("reason", "Threshold breach"),
                        supporting_volume=float(a.get("supporting_volume", 0.0)),
                        threshold_value=float(a.get("threshold_value", 0.0)),
                        model_used=a.get("model_used", "xgboost"),
                        expected_start=a.get("expected_start"),
                        expected_duration_minutes=a.get("expected_duration_minutes"),
                        notes=a.get("notes"),
                    )
                    db.add(alert_rec)
            db.commit()

    except Exception as exc:
        logger.error("Error during database initialization/seeding: %s", exc)
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
