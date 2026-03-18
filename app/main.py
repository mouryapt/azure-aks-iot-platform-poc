"""
Azure AKS IoT Platform POC - Biometric API
A Flask application simulating a biometric data ingestion service
deployed to AKS behind Azure App Gateway and Front Door.
"""

import os
import socket
import uuid
from datetime import datetime, timezone

from flask import Flask, jsonify, request

app = Flask(__name__)

# Application metadata
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
POD_NAME = os.getenv("POD_NAME", "unknown")
POD_NAMESPACE = os.getenv("POD_NAMESPACE", "default")

# Track startup time for uptime calculation
START_TIME = datetime.now(timezone.utc)

# In-memory device registry (simulated)
DEVICE_REGISTRY = {
    "iot-device-001": {"os": "Windows 11 IoT Enterprise", "compliant": True, "last_checkin": "2026-03-18T08:00:00Z"},
    "iot-device-002": {"os": "Windows 11 IoT Enterprise", "compliant": True, "last_checkin": "2026-03-18T07:45:00Z"},
    "iot-device-003": {"os": "Windows 11 IoT Enterprise", "compliant": False, "last_checkin": "2026-03-17T22:30:00Z"},
}


@app.route("/")
def index():
    """Root endpoint returning application info."""
    return jsonify({
        "application": "azure-aks-iot-platform-poc",
        "version": APP_VERSION,
        "description": "Biometric IoT Platform API — AKS + App Gateway + Front Door",
        "endpoints": {
            "health": "/health",
            "ready": "/ready",
            "info": "/api/info",
            "devices": "/api/devices",
            "biometric_ingest": "/api/biometric/ingest",
            "compliance_status": "/api/devices/compliance",
        },
    })


@app.route("/health")
def health():
    """
    Liveness probe endpoint.
    Used by App Gateway health probes and Kubernetes liveness checks.
    """
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }), 200


@app.route("/ready")
def ready():
    """
    Readiness probe endpoint.
    Used by Kubernetes to determine whether to route traffic to the pod.
    """
    return jsonify({
        "status": "ready",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }), 200


@app.route("/api/info")
def info():
    """Detailed application and runtime information."""
    uptime_seconds = (datetime.now(timezone.utc) - START_TIME).total_seconds()

    return jsonify({
        "application": "azure-aks-iot-platform-poc",
        "version": APP_VERSION,
        "runtime": {
            "hostname": socket.gethostname(),
            "pod_name": POD_NAME,
            "pod_namespace": POD_NAMESPACE,
            "uptime_seconds": round(uptime_seconds, 2),
            "start_time": START_TIME.isoformat(),
        },
        "infrastructure": {
            "ingress": "Azure App Gateway",
            "cdn": "Azure Front Door",
            "orchestrator": "AKS",
            "device_management": "Microsoft Intune",
        },
    })


@app.route("/api/devices")
def list_devices():
    """List registered IoT devices and their status."""
    devices = []
    for device_id, details in DEVICE_REGISTRY.items():
        devices.append({
            "device_id": device_id,
            "os": details["os"],
            "compliant": details["compliant"],
            "last_checkin": details["last_checkin"],
        })

    return jsonify({
        "total_devices": len(devices),
        "devices": devices,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })


@app.route("/api/devices/compliance")
def device_compliance():
    """Report device fleet compliance status (Intune simulation)."""
    total = len(DEVICE_REGISTRY)
    compliant = sum(1 for d in DEVICE_REGISTRY.values() if d["compliant"])
    non_compliant = total - compliant

    return jsonify({
        "fleet_size": total,
        "compliant_devices": compliant,
        "non_compliant_devices": non_compliant,
        "compliance_rate": round(compliant / total * 100, 1) if total > 0 else 0,
        "policy": "Windows 11 IoT Enterprise Baseline",
        "update_ring": "Production - Deferred 7 days",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })


@app.route("/api/biometric/ingest", methods=["POST"])
def biometric_ingest():
    """
    Simulated biometric data ingestion endpoint.
    Accepts device telemetry and returns a processing receipt.
    """
    data = request.get_json(silent=True) or {}
    device_id = data.get("device_id", "unknown")
    biometric_type = data.get("type", "fingerprint")

    receipt_id = str(uuid.uuid4())

    return jsonify({
        "receipt_id": receipt_id,
        "device_id": device_id,
        "biometric_type": biometric_type,
        "status": "accepted",
        "message": "Biometric data queued for processing",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }), 202


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    app.run(host="0.0.0.0", port=port, debug=False)
