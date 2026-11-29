from datetime import datetime, timezone
from typing import Dict, Optional
from pydantic import BaseModel, Field


class ServiceComponent(BaseModel):
    status: str = Field(..., description="Component status, e.g. operational, pending, degraded")
    details: Optional[str] = Field(None, description="Additional context or notes")


class HealthResponse(BaseModel):
    status: str = Field("healthy", description="Overall system health status")
    service: str = Field("TrafficSense AI Core", description="Service identifier")
    version: str = Field(..., description="Service release version")
    environment: str = Field(..., description="Active runtime environment")
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO-8601 UTC timestamp of health check",
    )
    uptime_seconds: float = Field(..., description="Service process uptime in seconds")
    components: Dict[str, ServiceComponent] = Field(
        default_factory=dict,
        description="Status of individual subcomponents and connectors",
    )
