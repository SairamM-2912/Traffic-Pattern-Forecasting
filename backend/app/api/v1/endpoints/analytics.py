"""
TrafficSense AI - Exploratory Data Analysis (EDA) Endpoints
Exposes historical pattern analysis, statistical metrics, heatmap, and insights.
"""
import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import Response

from app.schemas.analytics import (
    AnalyticsFilterParams,
    AnalyticsOverviewResponse,
    HourlyAnalysisResponse,
    DailyAnalysisResponse,
    JunctionAnalysisResponse,
    VehicleAnalysisResponse,
    HeatmapResponse,
    DirectionAnalysisResponse,
    StatisticalAnalysisResponse,
    InsightsResponse,
)
from app.services.analytics_service import analytics_service, AnalyticsServiceError

logger = logging.getLogger("trafficsense.api.analytics")
router = APIRouter()


def get_analytics_filters(
    dataset_id: Optional[str] = Query("pune-traffic", description="Target dataset ID"),
    junction: Optional[str] = Query(None, description="Filter by junction name"),
    camera_id: Optional[str] = Query(None, description="Filter by camera ID"),
    direction: Optional[str] = Query(None, description="Filter by direction"),
    vehicle_category: Optional[str] = Query(None, description="Filter by specific vehicle category"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
) -> AnalyticsFilterParams:
    return AnalyticsFilterParams(
        dataset_id=dataset_id,
        junction=junction,
        camera_id=camera_id,
        direction=direction,
        vehicle_category=vehicle_category,
        start_date=start_date,
        end_date=end_date,
    )


@router.get("/overview", response_model=AnalyticsOverviewResponse, summary="Get Dataset Analytical Overview")
def get_overview(filters: AnalyticsFilterParams = Depends(get_analytics_filters)) -> AnalyticsOverviewResponse:
    try:
        return analytics_service.get_overview(filters)
    except AnalyticsServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.exception("Unexpected error in get_overview")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/hourly", response_model=HourlyAnalysisResponse, summary="Get Diurnal Hourly Traffic Patterns")
def get_hourly_analysis(filters: AnalyticsFilterParams = Depends(get_analytics_filters)) -> HourlyAnalysisResponse:
    try:
        return analytics_service.get_hourly_analysis(filters)
    except AnalyticsServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.exception("Unexpected error in get_hourly_analysis")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/daily", response_model=DailyAnalysisResponse, summary="Get Daily Volume Trends and Observations")
def get_daily_analysis(filters: AnalyticsFilterParams = Depends(get_analytics_filters)) -> DailyAnalysisResponse:
    try:
        return analytics_service.get_daily_analysis(filters)
    except AnalyticsServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.exception("Unexpected error in get_daily_analysis")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/junctions", response_model=JunctionAnalysisResponse, summary="Get Junction Comparison and Coverage")
def get_junction_analysis(filters: AnalyticsFilterParams = Depends(get_analytics_filters)) -> JunctionAnalysisResponse:
    try:
        return analytics_service.get_junction_analysis(filters)
    except AnalyticsServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.exception("Unexpected error in get_junction_analysis")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/vehicles", response_model=VehicleAnalysisResponse, summary="Get Vehicle Category Modal Distribution")
def get_vehicle_analysis(filters: AnalyticsFilterParams = Depends(get_analytics_filters)) -> VehicleAnalysisResponse:
    try:
        return analytics_service.get_vehicle_analysis(filters)
    except AnalyticsServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.exception("Unexpected error in get_vehicle_analysis")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/heatmap", response_model=HeatmapResponse, summary="Get Date vs Hour Traffic Intensity Heatmap")
def get_heatmap(filters: AnalyticsFilterParams = Depends(get_analytics_filters)) -> HeatmapResponse:
    try:
        return analytics_service.get_heatmap_data(filters)
    except AnalyticsServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.exception("Unexpected error in get_heatmap")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/directions", response_model=DirectionAnalysisResponse, summary="Get Directional Flow Distribution")
def get_directions(filters: AnalyticsFilterParams = Depends(get_analytics_filters)) -> DirectionAnalysisResponse:
    try:
        return analytics_service.get_directional_analysis(filters)
    except AnalyticsServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.exception("Unexpected error in get_directions")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics", response_model=StatisticalAnalysisResponse, summary="Get Statistical Summary & Correlations")
def get_statistics(filters: AnalyticsFilterParams = Depends(get_analytics_filters)) -> StatisticalAnalysisResponse:
    try:
        return analytics_service.get_statistical_analysis(filters)
    except AnalyticsServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.exception("Unexpected error in get_statistics")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights", response_model=InsightsResponse, summary="Get Rule-Derived Factual Pattern Insights")
def get_insights(filters: AnalyticsFilterParams = Depends(get_analytics_filters)) -> InsightsResponse:
    try:
        return analytics_service.get_analytical_insights(filters)
    except AnalyticsServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.exception("Unexpected error in get_insights")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export", summary="Export Filtered EDA Data as CSV or JSON")
def export_data(
    filters: AnalyticsFilterParams = Depends(get_analytics_filters),
    format: str = Query("csv", pattern="^(csv|json)$", description="Export format: 'csv' or 'json'"),
) -> Response:
    try:
        content_bytes, media_type, filename = analytics_service.export_data(filters, export_format=format)
        return Response(
            content=content_bytes,
            media_type=media_type,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Access-Control-Expose-Headers": "Content-Disposition",
            },
        )
    except AnalyticsServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.exception("Unexpected error in export_data")
        raise HTTPException(status_code=500, detail=str(e))
