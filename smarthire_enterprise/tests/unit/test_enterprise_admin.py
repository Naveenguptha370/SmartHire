"""Unit tests for EnterpriseAdminConsoleService."""

from __future__ import annotations

from smarthire_enterprise.models.enums import JobStatus
from smarthire_enterprise.models.job import JobPosting
from smarthire_enterprise.models.user import UserAccount
from smarthire_enterprise.services.enterprise.admin_console import EnterpriseAdminConsoleService


def test_admin_console_user_moderation_and_overview() -> None:
    admin = EnterpriseAdminConsoleService()
    admin.diagnostics.register_probe("core", lambda: (True, "ok"))

    u1 = UserAccount(email="u1@dev.io", full_name="User One")
    u2 = UserAccount(email="u2@dev.io", full_name="User Two")
    admin.suspend_user(u2, admin_id="adm_1", reason="Policy violation")
    assert u2.is_suspended is True

    j1 = JobPosting(
        company_id="c1", recruiter_id="r1", title="SCAM FEE JOB",
        description="Pay registration fee upfront!", location="Remote", status=JobStatus.PUBLISHED,
    )
    admin.moderation.apply_assessment(j1)

    snap = admin.build_overview([u1, u2], [j1])
    assert snap.total_users == 2
    assert snap.suspended_users == 1
    assert snap.flagged_jobs == 1
    assert snap.audit_chain_valid is True
    assert snap.diagnostics.overall_status == "HEALTHY"

    admin.moderate_jobs_batch([j1], approve=False, admin_id="adm_1")
    assert j1.status == JobStatus.ARCHIVED
