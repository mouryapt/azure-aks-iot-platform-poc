"""
Intune policy validation tests for AKS IoT Platform POC.
Validates compliance policy and update ring JSON configurations.
Run with: pytest tests/test_intune.py -v
"""

import json
import os

import pytest

INTUNE_DIR = os.path.join(os.path.dirname(__file__), "..", "intune")


def read_intune_policy(filename):
    """Read and parse an Intune policy JSON file."""
    filepath = os.path.join(INTUNE_DIR, filename)
    with open(filepath, "r") as f:
        return json.load(f)


class TestCompliancePolicy:
    """Validate Windows 11 IoT Enterprise compliance policy."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.policy = read_intune_policy("compliance-policy.json")

    def test_policy_has_display_name(self):
        assert "displayName" in self.policy
        assert len(self.policy["displayName"]) > 0

    def test_policy_targets_windows(self):
        assert self.policy["platform"] == "windows10AndLater"

    def test_secure_boot_required(self):
        settings = self.policy["deviceCompliancePolicySettings"]
        assert settings["secureBootEnabled"] is True

    def test_bitlocker_required(self):
        settings = self.policy["deviceCompliancePolicySettings"]
        assert settings["bitLockerEnabled"] is True

    def test_tpm_required(self):
        settings = self.policy["deviceCompliancePolicySettings"]
        assert settings["tpmRequired"] is True
        assert settings["tpmMinimumVersion"] == "2.0"

    def test_firewall_required(self):
        settings = self.policy["deviceCompliancePolicySettings"]
        assert settings["firewallEnabled"] is True

    def test_password_policy(self):
        settings = self.policy["deviceCompliancePolicySettings"]
        assert settings["passwordRequired"] is True
        assert settings["passwordMinimumLength"] >= 8

    def test_has_assignments(self):
        assert "assignments" in self.policy
        assert len(self.policy["assignments"]) > 0


class TestUpdateRing:
    """Validate Windows Update Ring configuration."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.ring = read_intune_policy("update-ring.json")

    def test_ring_has_display_name(self):
        assert "displayName" in self.ring
        assert len(self.ring["displayName"]) > 0

    def test_feature_updates_deferred(self):
        assert self.ring["featureUpdatesDeferralPeriodInDays"] >= 7

    def test_quality_updates_deferred(self):
        assert self.ring["qualityUpdatesDeferralPeriodInDays"] >= 3

    def test_business_ready_only(self):
        assert self.ring["businessReadyUpdatesOnly"] == "businessReadyOnly"

    def test_user_pause_disabled(self):
        """Users should not be able to pause updates on IoT devices."""
        assert self.ring["userPauseAccess"] == "disabled"

    def test_has_deadline(self):
        assert self.ring["deadlineForQualityUpdatesInDays"] > 0

    def test_has_assignments(self):
        assert "assignments" in self.ring
        assert len(self.ring["assignments"]) > 0
