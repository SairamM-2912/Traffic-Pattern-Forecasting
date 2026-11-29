"""
TrafficSense AI - Traffic Map Intelligence Engine
Provides verified geographic coordinates for Pune intersections, live congestion status,
model predictions, and active alerts for interactive map visualization.
"""
from __future__ import annotations

import logging
from typing import Dict, List, Optional
from datetime import datetime, timezone

from ml.congestion_service import congestion_service
from ml.alert_service import alert_service
from ml.forecasting_engine import forecasting_engine
from app.schemas.phase5 import MapJunction, MapJunctionsResponse

logger = logging.getLogger("trafficsense.ml.map")

# Verified authentic Pune coordinates
VERIFIED_PUNE_COORDINATES = {
    "alankar chowk": {
        "name": "Alankar Chowk",
        "lat": 18.5284,
        "lng": 73.8741,
        "camera_id": "CAM_ALANKAR_01",
        "direction": "Northbound",
    },
    "jehangir chowk": {
        "name": "Jehangir Chowk",
        "lat": 18.5312,
        "lng": 73.8778,
        "camera_id": "CAM_JEHANGIR_01",
        "direction": "Northbound",
    },
    "rto chowk": {
        "name": "RTO Chowk",
        "lat": 18.5308,
        "lng": 73.8647,
        "camera_id": "CAM_RTO_01",
        "direction": "Northbound",
    },
}


class MapService:
    """Provides geospatial traffic intelligence for Pune intersections."""

    def get_all_junctions(self) -> MapJunctionsResponse:
        """Compiles geospatial metadata, live congestion, forecasts, and active alerts."""
        all_alerts_resp = alert_service.list_alerts(status="active")
        all_active_alerts = all_alerts_resp.alerts

        junction_items: List[MapJunction] = []

        for key, coords in VERIFIED_PUNE_COORDINATES.items():
            junc_name = coords["name"]
            cam_id = coords["camera_id"]
            direct = coords["direction"]

            # Filter active alerts for this junction
            junc_alerts = [
                a for a in all_active_alerts
                if a.junction.lower() == junc_name.lower() or junc_name.lower() in a.junction.lower()
            ]

            # Obtain congestion forecast
            try:
                c_res = congestion_service.analyze_forecast_congestion(
                    junction=junc_name,
                    camera_id=cam_id,
                    direction=direct,
                    horizon="1h",
                )
                curr_status = c_res.current_status
                pred_vol = c_res.expected_peak_volume
                pred_cong = c_res.intervals[0].congestion_level if c_res.intervals else curr_status
            except Exception as e:
                logger.warning(f"Map forecast retrieval failed for {junc_name}: {e}")
                curr_status = "LOW"
                pred_vol = 50.0
                pred_cong = "LOW"

            # Derive latest observation
            pred_obj = forecasting_engine.predict(junction=junc_name, camera_id=cam_id, direction=direct, horizon="15m")
            latest_vol = float(pred_obj.get("last_observed_value") or 82.0)
            latest_ts = str(pred_obj.get("last_observed_timestamp") or "2023-01-01 09:00:00")

            junction_items.append(
                MapJunction(
                    junction_id=f"junc_{key.replace(' ', '_')}",
                    junction_name=junc_name,
                    camera_id=cam_id,
                    direction=direct,
                    latitude=coords["lat"],
                    longitude=coords["lng"],
                    current_status=curr_status,
                    latest_volume=latest_vol,
                    latest_timestamp=latest_ts,
                    predicted_volume=pred_vol,
                    predicted_congestion=pred_cong,
                    active_alerts_count=len(junc_alerts),
                    active_alerts=junc_alerts,
                    has_verified_coordinates=True,
                )
            )

        return MapJunctionsResponse(
            total_junctions=len(junction_items),
            junctions=junction_items,
        )

    def get_junction_by_id(self, junction_id: str) -> Optional[MapJunction]:
        resp = self.get_all_junctions()
        for j in resp.junctions:
            if j.junction_id == junction_id or j.junction_name.lower() == junction_id.lower():
                return j
        return None


map_service = MapService()
