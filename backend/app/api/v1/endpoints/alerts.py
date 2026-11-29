"""
TrafficSense AI - Smart Traffic Alerts Endpoints
Exposes alert listing, inspection, on-demand generation, and lifecycle management.
"""
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Query, HTTPException, status
from pydantic import BaseModel

from ml.alert_service import alert_service
from app.schemas.phase5 import SmartAlert, AlertsResponse

router = APIRouter()


class AlertActionBody(BaseModel):
    notes: Optional[str] = None


@router.get("", response_model=AlertsResponse, summary="List and Filter Smart Alerts")
def get_alerts(
    junction: Optional[str] = Query(None, description="Filter by junction name"),
    severity: Optional[str] = Query(None, description="Filter by severity: INFO, WARNING, CRITICAL"),
    category: Optional[str] = Query(None, description="Filter by category"),
    status: Optional[str] = Query(None, description="Filter by status: active, acknowledged, resolved"),
) -> AlertsResponse:
    return alert_service.list_alerts(
        junction=junction,
        severity=severity,
        category=category,
        status=status,
    )


@router.get("/{alert_id}", response_model=SmartAlert, summary="Get Alert Details by ID")
def get_alert_by_id(alert_id: str) -> SmartAlert:
    alert = alert_service.get_alert_by_id(alert_id)
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alert with ID '{alert_id}' not found.",
        )
    return alert


@router.post("/generate", response_model=List[SmartAlert], summary="Generate Real-time Alerts from Active Forecasts")
def generate_alerts() -> List[SmartAlert]:
    return alert_service.generate_alerts_from_forecasts()


@router.patch("/{alert_id}/acknowledge", response_model=SmartAlert, summary="Mark Alert as Acknowledged")
def acknowledge_alert(alert_id: str, body: AlertActionBody = AlertActionBody()) -> SmartAlert:
    updated = alert_service.acknowledge_alert(alert_id, notes=body.notes)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alert '{alert_id}' not found.",
        )
    return updated


@router.patch("/{alert_id}/resolve", response_model=SmartAlert, summary="Mark Alert as Resolved")
def resolve_alert(alert_id: str, body: AlertActionBody = AlertActionBody()) -> SmartAlert:
    updated = alert_service.resolve_alert(alert_id, notes=body.notes)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alert '{alert_id}' not found.",
        )
    return updated
