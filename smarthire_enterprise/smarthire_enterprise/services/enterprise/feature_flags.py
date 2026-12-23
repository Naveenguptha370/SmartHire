"""Deterministic feature flags, percentage rollouts, and A/B experiment bucketing."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

from smarthire_enterprise.models.enums import TenantPlan


@dataclass
class FeatureFlag:
    """Feature toggle with tenant/plan targeting and deterministic rollout percentage."""

    key: str
    enabled: bool = True
    rollout_percentage: int = 100
    allowed_tenants: set[str] = field(default_factory=set)
    allowed_plans: set[TenantPlan] = field(default_factory=set)
    variants: tuple[str, ...] = ()


class FeatureFlagService:
    """Evaluates feature flags and A/B variants deterministically."""

    def __init__(self) -> None:
        self._flags: dict[str, FeatureFlag] = {}

    def define_flag(self, flag: FeatureFlag) -> FeatureFlag:
        """Register or update a feature flag."""
        self._flags[flag.key] = flag
        return flag

    @staticmethod
    def _bucket(key: str, subject_id: str) -> int:
        """Deterministic hash bucket in [0, 99]."""
        digest = hashlib.sha256(f"{key}:{subject_id}".encode("utf-8")).hexdigest()
        return int(digest[:8], 16) % 100

    def is_enabled(
        self,
        key: str,
        *,
        tenant_id: str = "default",
        plan: TenantPlan = TenantPlan.STARTER,
        subject_id: str | None = None,
    ) -> bool:
        """Evaluate whether a feature flag is active for a given tenant/plan/subject."""
        flag = self._flags.get(key)
        if not flag or not flag.enabled:
            return False
        if flag.allowed_tenants and tenant_id in flag.allowed_tenants:
            return True
        if flag.allowed_plans and plan not in flag.allowed_plans:
            return False
        if flag.rollout_percentage <= 0:
            return False
        if flag.rollout_percentage >= 100:
            return True
        return self._bucket(key, subject_id or tenant_id) < flag.rollout_percentage

    def assign_variant(self, key: str, subject_id: str, *, default: str = "control") -> str:
        """Deterministically assign an A/B experiment variant."""
        flag = self._flags.get(key)
        if not flag or not flag.enabled or not flag.variants:
            return default
        bucket = self._bucket(key, subject_id)
        idx = bucket % len(flag.variants)
        return flag.variants[idx]
