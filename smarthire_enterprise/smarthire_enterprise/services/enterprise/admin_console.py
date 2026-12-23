"""Unified enterprise admin console aggregating tenants, moderation, audit, and health."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.models.enums import AuditAction, ModerationStatus
from smarthire_enterprise.models.job import JobPosting
from smarthire_enterprise.models.user import UserAccount
from smarthire_enterprise.services.enterprise.health_diagnostics import (
    HealthDiagnosticsService,
    SystemDiagnosticsReport,
)
from smarthire_enterprise.services.enterprise.moderation import ContentModerationService
from smarthire_enterprise.services.enterprise.quotas import QuotaMeteringService
from smarthire_enterprise.services.enterprise.tenants import TenantManagementService
from smarthire_enterprise.services.security.audit_chain import AuditChainService


@dataclass(frozen=True, slots=True)
class AdminOverviewSnapshot:
    """Platform-wide administrative overview."""

    total_users: int
    active_users: int
    suspended_users: int
    flagged_jobs: int
    audit_chain_valid: bool
    audit_entries_count: int
    diagnostics: SystemDiagnosticsReport


class EnterpriseAdminConsoleService:
    """Coordinates administrative actions across users, jobs, tenants, audit, and health."""

    def __init__(
        self,
        *,
        tenants: TenantManagementService | None = None,
        quotas: QuotaMeteringService | None = None,
        moderation: ContentModerationService | None = None,
        audit: AuditChainService | None = None,
        diagnostics: HealthDiagnosticsService | None = None,
    ) -> None:
        self.tenants = tenants or TenantManagementService()
        self.quotas = quotas or QuotaMeteringService()
        self.moderation = moderation or ContentModerationService()
        self.audit = audit or AuditChainService()
        self.diagnostics = diagnostics or HealthDiagnosticsService()

    def suspend_user(self, user: UserAccount, *, admin_id: str, reason: str = "") -> UserAccount:
        """Suspend a user account and append a tamper-evident audit entry."""
        user.suspend()
        self.audit.record(
            actor_id=admin_id,
            action=AuditAction.MODERATION,
            entity_type="user",
            entity_id=user.id,
            tenant_id=user.tenant_id,
            metadata={"operation": "suspend", "reason": reason},
        )
        return user

    def reactivate_user(self, user: UserAccount, *, admin_id: str) -> UserAccount:
        """Reactivate a suspended user account and log audit event."""
        user.reactivate()
        self.audit.record(
            actor_id=admin_id,
            action=AuditAction.MODERATION,
            entity_type="user",
            entity_id=user.id,
            tenant_id=user.tenant_id,
            metadata={"operation": "reactivate"},
        )
        return user

    def moderate_jobs_batch(
        self,
        jobs: list[JobPosting],
        *,
        approve: bool,
        admin_id: str,
    ) -> int:
        """Approve or reject a batch of jobs and record audit entries."""
        count = 0
        for job in jobs:
            if approve:
                self.moderation.admin_approve(job)
            else:
                self.moderation.admin_reject(job)
            self.audit.record(
                actor_id=admin_id,
                action=AuditAction.MODERATION,
                entity_type="job",
                entity_id=job.id,
                tenant_id=job.tenant_id,
                metadata={"approved": approve},
            )
            count += 1
        return count

    def build_overview(
        self,
        users: list[UserAccount],
        jobs: list[JobPosting],
    ) -> AdminOverviewSnapshot:
        """Build a unified admin dashboard overview."""
        chain_ok, _ = self.audit.verify_integrity()
        diag = self.diagnostics.run_diagnostics()
        return AdminOverviewSnapshot(
            total_users=len(users),
            active_users=sum(1 for u in users if u.is_active),
            suspended_users=sum(1 for u in users if u.is_suspended),
            flagged_jobs=sum(1 for j in jobs if j.moderation_status == ModerationStatus.FLAGGED),
            audit_chain_valid=chain_ok,
            audit_entries_count=len(self.audit.query()),
            diagnostics=diag,
        )
