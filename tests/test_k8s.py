"""
Kubernetes manifest validation tests for AKS IoT Platform POC.
Validates YAML structure and security best practices.
Run with: pytest tests/test_k8s.py -v
"""

import os

import pytest
import yaml

K8S_DIR = os.path.join(os.path.dirname(__file__), "..", "k8s")


def read_k8s_manifest(filename):
    """Read and parse a Kubernetes YAML manifest."""
    filepath = os.path.join(K8S_DIR, filename)
    with open(filepath, "r") as f:
        return yaml.safe_load(f)


class TestDeploymentManifest:
    """Validate deployment.yaml structure and security."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.manifest = read_k8s_manifest("deployment.yaml")

    def test_deployment_kind(self):
        assert self.manifest["kind"] == "Deployment"

    def test_deployment_has_replicas(self):
        assert self.manifest["spec"]["replicas"] >= 2

    def test_runs_as_non_root(self):
        sec_ctx = self.manifest["spec"]["template"]["spec"]["securityContext"]
        assert sec_ctx["runAsNonRoot"] is True

    def test_has_resource_limits(self):
        container = self.manifest["spec"]["template"]["spec"]["containers"][0]
        assert "limits" in container["resources"]
        assert "requests" in container["resources"]

    def test_has_liveness_probe(self):
        container = self.manifest["spec"]["template"]["spec"]["containers"][0]
        assert "livenessProbe" in container
        assert container["livenessProbe"]["httpGet"]["path"] == "/health"

    def test_has_readiness_probe(self):
        container = self.manifest["spec"]["template"]["spec"]["containers"][0]
        assert "readinessProbe" in container
        assert container["readinessProbe"]["httpGet"]["path"] == "/ready"

    def test_has_startup_probe(self):
        container = self.manifest["spec"]["template"]["spec"]["containers"][0]
        assert "startupProbe" in container

    def test_rolling_update_strategy(self):
        assert self.manifest["spec"]["strategy"]["type"] == "RollingUpdate"


class TestServiceManifest:
    """Validate service.yaml structure."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.manifest = read_k8s_manifest("service.yaml")

    def test_service_kind(self):
        assert self.manifest["kind"] == "Service"

    def test_service_type_clusterip(self):
        """Service should be ClusterIP for App Gateway backend."""
        assert self.manifest["spec"]["type"] == "ClusterIP"

    def test_service_targets_correct_port(self):
        port = self.manifest["spec"]["ports"][0]
        assert port["targetPort"] == 8000


class TestIngressManifest:
    """Validate ingress.yaml for App Gateway Ingress Controller."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.manifest = read_k8s_manifest("ingress.yaml")

    def test_ingress_kind(self):
        assert self.manifest["kind"] == "Ingress"

    def test_uses_agic(self):
        """Should use Azure App Gateway Ingress Controller."""
        annotations = self.manifest["metadata"]["annotations"]
        assert annotations["kubernetes.io/ingress.class"] == "azure/application-gateway"

    def test_has_health_probe_annotation(self):
        annotations = self.manifest["metadata"]["annotations"]
        assert "appgw.ingress.kubernetes.io/health-probe-path" in annotations


class TestNetworkPolicyManifest:
    """Validate network-policy.yaml for biometric workload isolation."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.manifest = read_k8s_manifest("network-policy.yaml")

    def test_network_policy_kind(self):
        assert self.manifest["kind"] == "NetworkPolicy"

    def test_restricts_ingress(self):
        assert "Ingress" in self.manifest["spec"]["policyTypes"]

    def test_restricts_egress(self):
        assert "Egress" in self.manifest["spec"]["policyTypes"]

    def test_targets_biometric_api(self):
        selector = self.manifest["spec"]["podSelector"]["matchLabels"]
        assert selector["app"] == "biometric-api"
