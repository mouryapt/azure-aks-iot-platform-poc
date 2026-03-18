"""
Terraform configuration validation tests for AKS IoT Platform POC.
Validates HCL structure and best practices without making cloud API calls.
Run with: pytest tests/test_terraform.py -v
"""

import os
import re

import pytest

TERRAFORM_DIR = os.path.join(os.path.dirname(__file__), "..", "terraform")


def read_tf_file(filename):
    """Read a Terraform file and return its contents."""
    filepath = os.path.join(TERRAFORM_DIR, filename)
    with open(filepath, "r") as f:
        return f.read()


class TestMainTerraformConfig:
    """Validate main.tf structure and best practices."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.content = read_tf_file("main.tf")

    def test_required_version_constraint(self):
        """Terraform should have a version constraint."""
        assert "required_version" in self.content

    def test_azurerm_provider_defined(self):
        """Azure RM provider must be configured."""
        assert 'provider "azurerm"' in self.content

    def test_backend_configured(self):
        """Remote backend should be configured for state management."""
        assert 'backend "azurerm"' in self.content

    def test_resource_group_defined(self):
        """A resource group must be defined."""
        assert "azurerm_resource_group" in self.content

    def test_aks_cluster_defined(self):
        """AKS cluster resource must be present."""
        assert "azurerm_kubernetes_cluster" in self.content

    def test_acr_defined(self):
        """Azure Container Registry must be present."""
        assert "azurerm_container_registry" in self.content

    def test_vnet_defined(self):
        """Virtual network must be present."""
        assert "azurerm_virtual_network" in self.content

    def test_aks_subnet_defined(self):
        """Subnet for AKS must be present."""
        assert '"snet-aks"' in self.content

    def test_appgw_subnet_defined(self):
        """Subnet for App Gateway must be present."""
        assert '"snet-appgw"' in self.content

    def test_nsg_defined(self):
        """Network Security Groups must be present."""
        assert "azurerm_network_security_group" in self.content

    def test_application_gateway_defined(self):
        """Azure Application Gateway must be present."""
        assert "azurerm_application_gateway" in self.content

    def test_front_door_profile_defined(self):
        """Azure Front Door profile must be present."""
        assert "azurerm_cdn_frontdoor_profile" in self.content

    def test_front_door_endpoint_defined(self):
        """Azure Front Door endpoint must be present."""
        assert "azurerm_cdn_frontdoor_endpoint" in self.content

    def test_front_door_origin_group_defined(self):
        """Front Door origin group must be present."""
        assert "azurerm_cdn_frontdoor_origin_group" in self.content

    def test_key_vault_defined(self):
        """Azure Key Vault must be present for biometric secrets."""
        assert "azurerm_key_vault" in self.content

    def test_aks_uses_system_assigned_identity(self):
        """AKS should use managed identity, not service principal."""
        assert "SystemAssigned" in self.content

    def test_aks_network_plugin_azure(self):
        """AKS should use Azure CNI network plugin."""
        assert 'network_plugin' in self.content
        assert '"azure"' in self.content

    def test_acr_admin_disabled(self):
        """ACR admin access should be disabled for security."""
        assert re.search(r'admin_enabled\s*=\s*false', self.content)

    def test_aks_acr_role_assignment(self):
        """AKS should have AcrPull role on ACR."""
        assert "AcrPull" in self.content
        assert "azurerm_role_assignment" in self.content

    def test_keyvault_role_assignment(self):
        """AKS should have Key Vault Secrets User role."""
        assert "Key Vault Secrets User" in self.content

    def test_appgw_health_probe(self):
        """App Gateway should have a health probe configured."""
        assert "aks-health-probe" in self.content

    def test_front_door_health_probe(self):
        """Front Door origin group should have a health probe."""
        assert "health_probe" in self.content

    def test_log_analytics_workspace(self):
        """Monitoring via Log Analytics should be configured."""
        assert "azurerm_log_analytics_workspace" in self.content

    def test_tags_applied(self):
        """Resources should have tags for governance."""
        tag_count = self.content.count("tags = var.tags")
        assert tag_count >= 6, f"Expected at least 6 tagged resources, found {tag_count}"

    def test_key_vault_purge_protection(self):
        """Key Vault must have purge protection enabled."""
        assert "purge_protection_enabled" in self.content


class TestVariablesConfig:
    """Validate variables.tf structure."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.content = read_tf_file("variables.tf")

    def test_resource_group_variable(self):
        assert '"resource_group_name"' in self.content

    def test_location_variable(self):
        assert '"location"' in self.content

    def test_node_count_variable(self):
        assert '"node_count"' in self.content

    def test_node_vm_size_variable(self):
        assert '"node_vm_size"' in self.content

    def test_environment_variable(self):
        assert '"environment"' in self.content

    def test_appgw_subnet_variable(self):
        assert '"appgw_subnet_prefix"' in self.content

    def test_environment_validation(self):
        """Environment variable should have validation."""
        assert "validation" in self.content

    def test_variables_have_descriptions(self):
        """All variables should have descriptions."""
        var_blocks = re.findall(r'variable\s+"[^"]+"\s*\{', self.content)
        desc_count = self.content.count("description")
        assert desc_count >= len(var_blocks), \
            f"Found {len(var_blocks)} variables but only {desc_count} descriptions"

    def test_variables_have_types(self):
        """All variables should have type constraints."""
        var_blocks = re.findall(r'variable\s+"[^"]+"\s*\{', self.content)
        type_count = len(re.findall(r'^\s+type\s+=', self.content, re.MULTILINE))
        assert type_count >= len(var_blocks), \
            f"Found {len(var_blocks)} variables but only {type_count} type declarations"


class TestOutputsConfig:
    """Validate outputs.tf structure."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.content = read_tf_file("outputs.tf")

    def test_cluster_name_output(self):
        assert '"cluster_name"' in self.content

    def test_kube_config_output(self):
        assert "kube_config" in self.content

    def test_acr_login_server_output(self):
        assert '"acr_login_server"' in self.content

    def test_appgw_public_ip_output(self):
        assert '"appgw_public_ip"' in self.content

    def test_front_door_endpoint_output(self):
        assert '"front_door_endpoint"' in self.content

    def test_key_vault_uri_output(self):
        assert '"key_vault_uri"' in self.content

    def test_sensitive_outputs_marked(self):
        """Sensitive outputs like kubeconfig should be marked sensitive."""
        assert "sensitive   = true" in self.content

    def test_outputs_have_descriptions(self):
        """All outputs should have descriptions."""
        output_blocks = re.findall(r'output\s+"[^"]+"\s*\{', self.content)
        desc_count = self.content.count("description")
        assert desc_count >= len(output_blocks), \
            f"Found {len(output_blocks)} outputs but only {desc_count} descriptions"


class TestFileStructure:
    """Validate that all expected Terraform files exist."""

    @pytest.mark.parametrize("filename", [
        "main.tf",
        "variables.tf",
        "outputs.tf",
    ])
    def test_terraform_file_exists(self, filename):
        filepath = os.path.join(TERRAFORM_DIR, filename)
        assert os.path.isfile(filepath), f"Missing Terraform file: {filename}"

    @pytest.mark.parametrize("filename", [
        "main.tf",
        "variables.tf",
        "outputs.tf",
    ])
    def test_terraform_file_not_empty(self, filename):
        content = read_tf_file(filename)
        assert len(content.strip()) > 0, f"Terraform file is empty: {filename}"
