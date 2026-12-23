"""Data retention policies, legal-hold exemptions, and scheduled archival/purge sweeps."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from smarthire_enterprise.models.ats import JobApplication


@dataclass(frozen=True, slots=True)
class RetentionPolicy:
    """Retention rule for a specific entity type and tenant."""

    tenant_id: str
    entity_type: str
    retain_days: int
    action: str = "ARCHIVE"  # ARCHIVE | ANONYMIZE | PURGE


@dataclass(frozen=True, slots=True)
class RetentionSweepReport:
    """Summary of records processed and skipped during a retention sweep."""

    evaluated_count: int
    affected_ids: tuple[str, ...]
    skipped_legal_hold_ids: tuple[str, ...]
    action_applied: str


class DataRetentionService:
    """Enforces configurable data retention policies with legal-hold protection."""

    def __init__(self) -> None:
        self._policies: dict[tuple[str, str], RetentionPolicy] = {}
        self._legal_holds: set[str] = set()

    def set_policy(self, policy: RetentionPolicy) -> RetentionPolicy:
        """Register or update a retention policy."""
        self._policies[(policy.tenant_id, policy.entity_type)] = policy
        return policy

    def place_legal_hold(self, entity_id: str) -> None:
        """Exempt an entity from automated archival or deletion."""
        self._legal_holds.add(entity_id)

    def release_legal_hold(self, entity_id: str) -> None:
        """Remove legal hold from an entity."""
        self._legal_holds.discard(entity_id)

    def sweep_applications(
        self,
        tenant_id: str,
        applications: list[JobApplication],
        *,
        now: datetime | None = None,
    ) -> RetentionSweepReport:
        """Evaluate applications against the tenant's retention policy."""
        policy = self._policies.get((tenant_id, "application"))
        if not policy:
            return RetentionSweepReport(0, (), (), "NONE")

        ts = now or datetime.now(timezone.utc)
        cutoff = ts - timedelta(days=policy.retain_days)
        affected: list[str] = []
        held: list[str] = []

        tenant_apps = [a for a in applications if a.tenant_id == tenant_id and not a.is_deleted]
        for app in tenant_apps:
            updated = (
                app.updated_at.replace(tzinfo=timezone.utc)
                if app.updated_at.tzinfo is None
                else app.updated_at
            )
            if updated > cutoff:
                continue
            if app.id in self._legal_holds:
                held.append(app.id)
                continue
            if policy.action in {"ARCHIVE", "PURGE"}:
                app.soft_delete("retention_policy")
            affected.append(app.id)

        return RetentionSweepReport(
            evaluated_count=len(tenant_apps),
            affected_ids=tuple(affected),
            skipped_legal_hold_ids=tuple(held),
            action_applied=policy.action,
        )
