"""
Unit tests for API routing layer in VERIDIAN.
"""

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_api_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["pipeline_ready"] is True

def test_api_verify_claim():
    payload = {"claim": "Scientists observed gravitational waves from binary neutron stars."}
    response = client.post("/api/v1/verify/claim", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "investigation_id" in data
    assert "overall_status" in data
    assert "claims" in data

def test_api_verify_text():
    payload = {
        "text": "The Ministry of Finance published the quarterly GDP numbers showing a 7.2% annual growth rate."
    }
    response = client.post("/api/v1/verify/text", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "investigation_id" in data
    assert "grounded_synthesis" in data
    assert len(data["claims"]) >= 1
