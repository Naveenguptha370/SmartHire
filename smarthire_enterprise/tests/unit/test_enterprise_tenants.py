"""Unit tests for TenantManagementService."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import ConflictError, ValidationError
from smarthire_enterprise.models.enums import TenantPlan
from smarthire_enterprise.services.enterprise.tenants import TenantManagementService


def test_tenant_provisioning_domain_and_ip_allowlist() -> None:
    svc = TenantManagementService()
    t = svc.create_tenant("TechNova Inc", "technova", plan=TenantPlan.ENTERPRISE, primary_domain="technova.dev")
    assert t.domain_verified is False

    with pytest.raises(ConflictError):
        svc.create_tenant("Dup", "technova")

    with pytest.raises(ValidationError):
        svc.verify_domain(t.id, "wrong-token")
    svc.verify_domain(t.id, t.domain_verification_token)
    assert t.domain_verified is True

    svc.set_ip_allowlist(t.id, ["10.0.0.0/8"])
    assert svc.is_ip_allowed(t.id, "10.1.2.3") is True
    assert svc.is_ip_allowed(t.id, "192.168.1.1") is False
