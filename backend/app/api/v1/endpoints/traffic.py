from fastapi import APIRouter

router = APIRouter()


@router.get("/status", tags=["Traffic Telemetry"])
def get_traffic_telemetry_status():
    """
    Status endpoint for real-time sensor network and telemetry ingress.
    Full ingestion pipeline to be integrated in future phases.
    """
    return {
        "status": "ready",
        "description": "Traffic telemetry ingestion endpoint skeleton.",
        "active_sensors": 0,
        "streaming_enabled": False,
    }
