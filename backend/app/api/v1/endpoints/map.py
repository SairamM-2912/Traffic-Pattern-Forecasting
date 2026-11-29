"""
TrafficSense AI - Traffic Map Intelligence Endpoints
Exposes geospatial junction telemetry, verified Pune coordinates, and live congestion overlays.
"""
from typing import Optional
from fastapi import APIRouter, HTTPException, status

from ml.map_service import map_service
from app.schemas.phase5 import MapJunction, MapJunctionsResponse

router = APIRouter()


@router.get("/junctions", response_model=MapJunctionsResponse, summary="Get Geospatial Data for all Pune Junctions")
def get_map_junctions() -> MapJunctionsResponse:
    return map_service.get_all_junctions()


@router.get("/junctions/{junction_id}", response_model=MapJunction, summary="Get Geospatial Data for a Single Junction")
def get_map_junction(junction_id: str) -> MapJunction:
    junc = map_service.get_junction_by_id(junction_id)
    if not junc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Junction '{junction_id}' not found.",
        )
    return junc
