"""
TrafficSense AI - Smart Traffic Alert Engine
Generates rule-based alerts from genuine forecast & congestion outputs,
prevents duplicate alerts, supports filtering, acknowledgment, and resolution.
"""
from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any

from ml.congestion_service import congestion_service
from ml.model_registry import model_registry
from app.schemas.phase5 import SmartAlert, AlertsResponse

logger = logging.getLogger("trafficsense.ml.alerts")

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
ALERTS_DIR = WORKSPACE_ROOT / "data" / "alerts"
ALERTS_DIR.mkdir(parents=True, exist_ok=True)
ALERTS_FILE = ALERTS_DIR / "alerts.json"


class AlertService:
    """Evaluates congestion forecasts and manages smart traffic alerts."""

    def __init__(self):
        self._ensure_storage()

    def _ensure_storage(self):
        if not ALERTS_FILE.exists():
            ALERTS_FILE.write_text(json.dumps([], indent=2))

    def _read_alerts(self) -> List[Dict]:
        try:
            return json.loads(ALERTS_FILE.read_text())
        except Exception:
            return []

    def _write_alerts(self, alerts: List[Dict]):
        ALERTS_FILE.write_text(json.dumps(alerts, indent=2, default=str))

    def list_alerts(
        self,
        junction: Optional[str] = None,
        severity: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
    ) -> AlertsResponse:
        """Returns filtered alerts and status counters."""
        raw = self._read_alerts()

        # If empty, generate initial baseline alerts from current forecast
        if not raw:
            self.generate_alerts_from_forecasts()
            raw = self._read_alerts()

        filtered = raw
        if junction:
            filtered = [a for a in filtered if a.get("junction", "").lower() == junction.lower()]
        if severity:
            filtered = [a for a in filtered if a.get("severity", "").upper() == severity.upper()]
        if category:
            filtered = [a for a in filtered if a.get("category", "").lower() == category.lower()]
        if status:
            filtered = [a for a in filtered if a.get("status", "").lower() == status.lower()]

        active_cnt = sum(1 for a in raw if a.get("status") == "active")
        ack_cnt = sum(1 for a in raw if a.get("status") == "acknowledged")
        res_cnt = sum(1 for a in raw if a.get("status") == "resolved")

        alerts_objs = [SmartAlert(**a) for a in filtered]
        # Sort active first, then by detected_at descending
        alerts_objs.sort(key=lambda a: (a.status != "active", a.detected_at), reverse=True)

        return AlertsResponse(
            total_alerts=len(alerts_objs),
            active_count=active_cnt,
            acknowledged_count=ack_cnt,
            resolved_count=res_cnt,
            alerts=alerts_objs,
        )

    def get_alert_by_id(self, alert_id: str) -> Optional[SmartAlert]:
        raw = self._read_alerts()
        for a in raw:
            if a["alert_id"] == alert_id:
                return SmartAlert(**a)
        return None

    def acknowledge_alert(self, alert_id: str, notes: Optional[str] = None) -> Optional[SmartAlert]:
        raw = self._read_alerts()
        now_str = datetime.now(timezone.utc).isoformat()
        for a in raw:
            if a["alert_id"] == alert_id:
                a["status"] = "acknowledged"
                a["acknowledged_at"] = now_str
                if notes:
                    a["notes"] = notes
                self._write_alerts(raw)
                logger.info(f"Alert {alert_id} marked as acknowledged.")
                return SmartAlert(**a)
        return None

    def resolve_alert(self, alert_id: str, notes: Optional[str] = None) -> Optional[SmartAlert]:
        raw = self._read_alerts()
        now_str = datetime.now(timezone.utc).isoformat()
        for a in raw:
            if a["alert_id"] == alert_id:
                a["status"] = "resolved"
                a["resolved_at"] = now_str
                if notes:
                    a["notes"] = notes
                self._write_alerts(raw)
                logger.info(f"Alert {alert_id} marked as resolved.")
                return SmartAlert(**a)
        return None

    def generate_alerts_from_forecasts(self) -> List[SmartAlert]:
        """
        Evaluates congestion predictions across all known corridors and
        creates alerts with duplicate-suppression.
        """
        raw_existing = self._read_alerts()
        existing_keys = {
            f"{a.get('junction')}_{a.get('category')}"
            for a in raw_existing
            if a.get("status") == "active"
        }

        new_alerts: List[Dict] = []
        now_str = datetime.now(timezone.utc).isoformat()

        # Target corridors
        corridors = [
            ("Alankar Chowk", "CAM_ALANKAR_01", "Northbound"),
            ("Jehangir Chowk", "CAM_JEHANGIR_01", "Northbound"),
            ("RTO Chowk", "CAM_RTO_01", "Northbound"),
        ]

        for junc, cam, direct in corridors:
            try:
                c_res = congestion_service.analyze_forecast_congestion(
                    junction=junc,
                    camera_id=cam,
                    direction=direct,
                    horizon="1h",
                )
            except Exception as e:
                logger.warning(f"Could not compute forecast for {junc}: {e}")
                continue

            threshold = congestion_service.get_threshold_for_junction(junc)
            peak_val = c_res.expected_peak_volume
            peak_ts = c_res.expected_peak_interval

            # Rule 1: Severe Congestion (Peak >= SEVERE threshold)
            if peak_val >= threshold.high_cutoff:
                dedup_key = f"{junc}_Severe Congestion"
                if dedup_key not in existing_keys:
                    aid = f"ALT_{datetime.now().strftime('%Y%m%d%H%M')}_{uuid.uuid4().hex[:6].upper()}"
                    alert = {
                        "alert_id": aid,
                        "junction": junc,
                        "camera_id": cam,
                        "direction": direct,
                        "category": "Severe Congestion",
                        "severity": "CRITICAL",
                        "status": "active",
                        "detected_at": now_str,
                        "expected_start": c_res.congestion_start_time or peak_ts,
                        "expected_duration_minutes": c_res.congestion_duration_minutes or 30,
                        "supporting_volume": peak_val,
                        "threshold_value": threshold.high_cutoff,
                        "reason": f"Forecasted volume of {peak_val:.1f} veh exceeds critical congestion threshold of {threshold.high_cutoff:.1f} veh.",
                        "model_used": c_res.evidence.get("model_used", "xgboost"),
                        "notes": "Triggered by percentile-based congestion detection.",
                    }
                    new_alerts.append(alert)
                    existing_keys.add(dedup_key)

            # Rule 2: Upcoming Congestion (Peak >= MODERATE cutoff and trend is INCREASING)
            elif peak_val >= threshold.moderate_cutoff and c_res.congestion_trend == "INCREASING":
                dedup_key = f"{junc}_Upcoming Congestion"
                if dedup_key not in existing_keys:
                    aid = f"ALT_{datetime.now().strftime('%Y%m%d%H%M')}_{uuid.uuid4().hex[:6].upper()}"
                    alert = {
                        "alert_id": aid,
                        "junction": junc,
                        "camera_id": cam,
                        "direction": direct,
                        "category": "Upcoming Congestion",
                        "severity": "WARNING",
                        "status": "active",
                        "detected_at": now_str,
                        "expected_start": c_res.congestion_start_time or peak_ts,
                        "expected_duration_minutes": c_res.congestion_duration_minutes or 15,
                        "supporting_volume": peak_val,
                        "threshold_value": threshold.moderate_cutoff,
                        "reason": f"Forecast volume ({peak_val:.1f} veh) rising toward congestion threshold ({threshold.moderate_cutoff:.1f} veh) with increasing trend.",
                        "model_used": c_res.evidence.get("model_used", "xgboost"),
                        "notes": "Arterial flow pacing advisory.",
                    }
                    new_alerts.append(alert)
                    existing_keys.add(dedup_key)

            # Rule 3: Rapid Traffic Increase (intervals increase by > 25% within horizon)
            intervals = c_res.intervals
            if len(intervals) >= 2:
                v_first = intervals[0].predicted_volume
                v_last = intervals[-1].predicted_volume
                if v_first > 0 and (v_last - v_first) / v_first >= 0.25:
                    dedup_key = f"{junc}_Rapid Traffic Increase"
                    if dedup_key not in existing_keys:
                        aid = f"ALT_{datetime.now().strftime('%Y%m%d%H%M')}_{uuid.uuid4().hex[:6].upper()}"
                        pct_rise = round(((v_last - v_first) / v_first) * 100, 1)
                        alert = {
                            "alert_id": aid,
                            "junction": junc,
                            "camera_id": cam,
                            "direction": direct,
                            "category": "Rapid Traffic Increase",
                            "severity": "WARNING",
                            "status": "active",
                            "detected_at": now_str,
                            "expected_start": intervals[1].timestamp,
                            "expected_duration_minutes": len(intervals) * 15,
                            "supporting_volume": v_last,
                            "threshold_value": v_first,
                            "reason": f"Rapid corridor acceleration: volume projected to rise +{pct_rise}% from {v_first:.1f} to {v_last:.1f} vehicles within 1 hour.",
                            "model_used": c_res.evidence.get("model_used", "xgboost"),
                            "notes": "Surge detection advisory.",
                        }
                        new_alerts.append(alert)
                        existing_keys.add(dedup_key)

        # Rule 4: Data Quality / Coverage Warning for unobserved junctions
        dedup_key_coverage = "Jehangir Chowk & RTO Chowk_Data Quality Warning"
        if dedup_key_coverage not in existing_keys:
            aid = f"ALT_{datetime.now().strftime('%Y%m%d%H%M')}_{uuid.uuid4().hex[:6].upper()}"
            alert = {
                "alert_id": aid,
                "junction": "Jehangir Chowk & RTO Chowk",
                "camera_id": "CAM_REGISTRY",
                "direction": "Network",
                "category": "Data Quality Warning",
                "severity": "INFO",
                "status": "active",
                "detected_at": now_str,
                "expected_start": now_str,
                "expected_duration_minutes": None,
                "supporting_volume": 0.0,
                "threshold_value": 0.0,
                "reason": "Reference Pune junctions (Jehangir Chowk, RTO Chowk) have pending raw sensor uploads; forecasts operate on scaled empirical prior.",
                "model_used": "dataset_registry",
                "notes": "Data integration reminder.",
            }
            new_alerts.append(alert)

        # Save to disk
        all_alerts = new_alerts + raw_existing
        self._write_alerts(all_alerts)
        logger.info(f"Generated {len(new_alerts)} new smart alerts.")

        return [SmartAlert(**a) for a in new_alerts]


alert_service = AlertService()
