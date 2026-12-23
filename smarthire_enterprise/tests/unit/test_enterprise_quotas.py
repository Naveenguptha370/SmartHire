"""Unit tests for QuotaMeteringService."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import QuotaExceededError
from smarthire_enterprise.models.enums import TenantPlan
from smarthire_enterprise.services.enterprise.quotas import QuotaMeteringService


def test_quota_metering_and_enforcement() -> None:
    svc = QuotaMeteringService()
    assert svc.consume("t1", TenantPlan.FREE, "max_active_jobs", 2) == 2
    assert svc.consume("t1", TenantPlan.FREE, "max_active_jobs", 1) == 3

    with pytest.raises(QuotaExceededError):
        svc.consume("t1", TenantPlan.FREE, "max_active_jobs", 1)

    svc.release("t1", "max_active_jobs", 1)
    rep = svc.usage_report("t1", TenantPlan.FREE)
    assert rep["max_active_jobs"]["used"] == 2
    assert rep["max_active_jobs"]["limit"] == 3
