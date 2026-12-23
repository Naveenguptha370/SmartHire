"""Subscription plan limits, usage metering, and quota enforcement."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.core.exceptions import QuotaExceededError
from smarthire_enterprise.models.enums import TenantPlan


@dataclass(frozen=True, slots=True)
class PlanLimits:
    """Resource limits per subscription tier."""

    max_active_jobs: int
    max_recruiters: int
    max_monthly_resume_parses: int
    max_webhooks: int


class QuotaMeteringService:
    """Tracks per-tenant resource consumption and enforces subscription quotas."""

    PLAN_LIMITS: dict[TenantPlan, PlanLimits] = {
        TenantPlan.FREE: PlanLimits(3, 1, 50, 0),
        TenantPlan.STARTER: PlanLimits(15, 5, 500, 2),
        TenantPlan.GROWTH: PlanLimits(100, 25, 5000, 10),
        TenantPlan.ENTERPRISE: PlanLimits(10000, 500, 250000, 100),
    }

    def __init__(self) -> None:
        self._usage: dict[tuple[str, str], int] = {}

    def get_limit(self, plan: TenantPlan, metric: str) -> int:
        """Return configured limit for a metric on a given TenantPlan."""
        limits = self.PLAN_LIMITS[plan]
        if not hasattr(limits, metric):
            raise ValueError(f"Unknown quota metric '{metric}'")
        return int(getattr(limits, metric))

    def get_usage(self, tenant_id: str, metric: str) -> int:
        """Return current usage count for (tenant_id, metric)."""
        return self._usage.get((tenant_id, metric), 0)

    def consume(
        self,
        tenant_id: str,
        plan: TenantPlan,
        metric: str,
        amount: int = 1,
    ) -> int:
        """Increment usage if within quota; otherwise raise QuotaExceededError."""
        limit = self.get_limit(plan, metric)
        current = self.get_usage(tenant_id, metric)
        if current + amount > limit:
            raise QuotaExceededError(
                f"Tenant {tenant_id} exceeded {metric} quota ({current + amount}/{limit} on {plan.value})"
            )
        self._usage[(tenant_id, metric)] = current + amount
        return self._usage[(tenant_id, metric)]

    def release(self, tenant_id: str, metric: str, amount: int = 1) -> int:
        """Decrement usage (e.g. when a job is closed or recruiter removed)."""
        current = self.get_usage(tenant_id, metric)
        updated = max(0, current - amount)
        self._usage[(tenant_id, metric)] = updated
        return updated

    def usage_report(self, tenant_id: str, plan: TenantPlan) -> dict[str, dict[str, float | int]]:
        """Return usage, limit, and utilization percentage for all metrics."""
        metrics = (
            "max_active_jobs",
            "max_recruiters",
            "max_monthly_resume_parses",
            "max_webhooks",
        )
        report: dict[str, dict[str, float | int]] = {}
        for m in metrics:
            used = self.get_usage(tenant_id, m)
            limit = self.get_limit(plan, m)
            pct = round((used / limit) * 100.0, 2) if limit > 0 else 100.0
            report[m] = {"used": used, "limit": limit, "utilization_pct": pct}
        return report
