"""
Unit tests for the Azure AKS IoT Platform Biometric API.
Run with: pytest tests/test_app.py -v
"""

import json
import sys
import os

import pytest

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from main import app


@pytest.fixture
def client():
    """Create a Flask test client."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


class TestHealthEndpoint:
    """Tests for the /health liveness probe (App Gateway health check)."""

    def test_health_returns_200(self, client):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_healthy_status(self, client):
        response = client.get("/health")
        data = json.loads(response.data)
        assert data["status"] == "healthy"

    def test_health_includes_timestamp(self, client):
        response = client.get("/health")
        data = json.loads(response.data)
        assert "timestamp" in data


class TestReadinessEndpoint:
    """Tests for the /ready readiness probe."""

    def test_ready_returns_200(self, client):
        response = client.get("/ready")
        assert response.status_code == 200

    def test_ready_returns_ready_status(self, client):
        response = client.get("/ready")
        data = json.loads(response.data)
        assert data["status"] == "ready"


class TestRootEndpoint:
    """Tests for the / root endpoint."""

    def test_root_returns_200(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_root_returns_application_name(self, client):
        response = client.get("/")
        data = json.loads(response.data)
        assert data["application"] == "azure-aks-iot-platform-poc"

    def test_root_lists_endpoints(self, client):
        response = client.get("/")
        data = json.loads(response.data)
        assert "endpoints" in data
        assert "health" in data["endpoints"]
        assert "ready" in data["endpoints"]


class TestInfoEndpoint:
    """Tests for the /api/info endpoint."""

    def test_info_returns_200(self, client):
        response = client.get("/api/info")
        assert response.status_code == 200

    def test_info_includes_infrastructure(self, client):
        response = client.get("/api/info")
        data = json.loads(response.data)
        assert "infrastructure" in data
        assert data["infrastructure"]["ingress"] == "Azure App Gateway"
        assert data["infrastructure"]["cdn"] == "Azure Front Door"
        assert data["infrastructure"]["device_management"] == "Microsoft Intune"

    def test_info_includes_runtime(self, client):
        response = client.get("/api/info")
        data = json.loads(response.data)
        assert "runtime" in data
        assert "uptime_seconds" in data["runtime"]


class TestDevicesEndpoint:
    """Tests for the /api/devices endpoint."""

    def test_devices_returns_200(self, client):
        response = client.get("/api/devices")
        assert response.status_code == 200

    def test_devices_returns_device_list(self, client):
        response = client.get("/api/devices")
        data = json.loads(response.data)
        assert "devices" in data
        assert data["total_devices"] == 3

    def test_devices_have_windows_iot_os(self, client):
        response = client.get("/api/devices")
        data = json.loads(response.data)
        for device in data["devices"]:
            assert device["os"] == "Windows 11 IoT Enterprise"


class TestComplianceEndpoint:
    """Tests for the /api/devices/compliance endpoint (Intune simulation)."""

    def test_compliance_returns_200(self, client):
        response = client.get("/api/devices/compliance")
        assert response.status_code == 200

    def test_compliance_includes_rate(self, client):
        response = client.get("/api/devices/compliance")
        data = json.loads(response.data)
        assert "compliance_rate" in data
        assert data["compliance_rate"] > 0

    def test_compliance_references_intune_policy(self, client):
        response = client.get("/api/devices/compliance")
        data = json.loads(response.data)
        assert data["policy"] == "Windows 11 IoT Enterprise Baseline"
        assert "update_ring" in data


class TestBiometricIngestEndpoint:
    """Tests for the /api/biometric/ingest endpoint."""

    def test_ingest_returns_202(self, client):
        response = client.post("/api/biometric/ingest",
                               json={"device_id": "iot-device-001", "type": "fingerprint"})
        assert response.status_code == 202

    def test_ingest_returns_receipt(self, client):
        response = client.post("/api/biometric/ingest",
                               json={"device_id": "iot-device-001", "type": "fingerprint"})
        data = json.loads(response.data)
        assert "receipt_id" in data
        assert data["status"] == "accepted"

    def test_ingest_handles_empty_body(self, client):
        response = client.post("/api/biometric/ingest",
                               content_type="application/json")
        assert response.status_code == 202


class TestContentType:
    """Verify all GET endpoints return JSON."""

    @pytest.mark.parametrize("endpoint", [
        "/", "/health", "/ready", "/api/info", "/api/devices", "/api/devices/compliance"
    ])
    def test_json_content_type(self, client, endpoint):
        response = client.get(endpoint)
        assert response.content_type == "application/json"
