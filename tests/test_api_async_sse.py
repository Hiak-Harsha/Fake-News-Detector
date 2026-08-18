"""
Integration tests for asynchronous investigation dispatch, DB persistence, and SSE endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_async_investigation_dispatch_immediate():
    payload = {
        "input_text": "Researchers at Oxford University published findings on rapid battery charging.",
        "input_type": "ARTICLE",
        "depth_mode": "QUICK"
    }
    response = client.post("/api/v1/investigations", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "investigation_id" in data
    assert data["status"] == "QUEUED"
    assert data["investigation_id"].startswith("inv_")

def test_get_investigation_status():
    payload = {
        "input_text": "Solar energy generation records confirmed by European grid operators in 2026.",
        "input_type": "CLAIM",
        "depth_mode": "QUICK"
    }
    resp = client.post("/api/v1/investigations", json=payload)
    inv_id = resp.json()["investigation_id"]

    status_resp = client.get(f"/api/v1/investigations/{inv_id}/status")
    assert status_resp.status_code == 200
    assert status_resp.json()["status"] in ["QUEUED", "PROCESSING", "COMPLETED"]

def test_legacy_direct_verify_claim():
    payload = {"claim": "WHO announced updated guidelines for global clean water access."}
    resp = client.post("/api/v1/verify/claim", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert "investigation_id" in data
    assert "overall_status" in data
    assert len(data["claims"]) == 1
