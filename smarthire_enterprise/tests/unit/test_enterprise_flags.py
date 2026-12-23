"""Unit tests for FeatureFlagService."""

from __future__ import annotations

from smarthire_enterprise.models.enums import TenantPlan
from smarthire_enterprise.services.enterprise.feature_flags import (
    FeatureFlag,
    FeatureFlagService,
)


def test_feature_flag_targeting_and_ab_variants() -> None:
    svc = FeatureFlagService()
    svc.define_flag(
        FeatureFlag(
            key="ai_rediscovery",
            enabled=True,
            rollout_percentage=100,
            allowed_plans={TenantPlan.ENTERPRISE},
            allowed_tenants={"beta_org"},
        )
    )
    assert svc.is_enabled("ai_rediscovery", tenant_id="other", plan=TenantPlan.FREE) is False
    assert svc.is_enabled("ai_rediscovery", tenant_id="beta_org", plan=TenantPlan.FREE) is True
    assert svc.is_enabled("ai_rediscovery", tenant_id="ent_1", plan=TenantPlan.ENTERPRISE) is True

    svc.define_flag(
        FeatureFlag(key="match_ui_exp", enabled=True, variants=("control", "treatment_a", "treatment_b"))
    )
    v1 = svc.assign_variant("match_ui_exp", "user_42")
    v2 = svc.assign_variant("match_ui_exp", "user_42")
    assert v1 == v2
    assert v1 in {"control", "treatment_a", "treatment_b"}
