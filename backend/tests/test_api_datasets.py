"""
API Endpoint Integration Tests for /api/datasets.
Tests route registrations and endpoint controllers directly.
"""
from app.main import app
from app.api.v1.endpoints.datasets import (
    list_datasets,
    get_datasets_status,
    get_dataset_profile,
    get_data_quality,
    get_dataset_preview,
    download_cleaned_dataset,
)


def test_api_dataset_routes_registered():
    paths = app.openapi()["paths"]
    assert "/api/datasets" in paths
    assert "/api/datasets/status" in paths
    assert "/api/datasets/upload" in paths
    assert "/api/datasets/{dataset_id}/profile" in paths
    assert "/api/datasets/{dataset_id}/quality" in paths
    assert "/api/datasets/{dataset_id}/process" in paths
    assert "/api/datasets/{dataset_id}/preview" in paths
    assert "/api/datasets/{dataset_id}/download" in paths


def test_api_list_datasets():
    data = list_datasets()
    assert data.total >= 1
    assert any(d.id == "pune-traffic" for d in data.datasets)


def test_api_datasets_status():
    st = get_datasets_status()
    assert st["status"] == "ready"
    assert st["total_datasets"] >= 1


def test_api_get_profile():
    prof = get_dataset_profile("pune-traffic")
    assert prof.total_records > 0
    assert "Alankar Chowk" in prof.detected_junctions


def test_api_get_quality():
    qual = get_data_quality("pune-traffic")
    assert qual.total_records > 0
    assert qual.overall_health_score >= 80.0


def test_api_preview_dataset():
    prev = get_dataset_preview("pune-traffic", page=1, limit=10, search=None)
    assert prev.total_rows > 0
    assert len(prev.rows) > 0
    assert "total_vehicles" in prev.columns


def test_api_download_cleaned_dataset():
    res = download_cleaned_dataset("pune-traffic")
    assert res.media_type == "text/csv"
    assert "cleaned_traffic.csv" in res.filename
