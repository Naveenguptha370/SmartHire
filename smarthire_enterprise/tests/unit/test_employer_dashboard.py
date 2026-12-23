"""Unit tests for EmployerDashboardService."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from smarthire_enterprise.models.enums import JobStatus
from smarthire_enterprise.models.job import JobPosting, JobRequisition
from smarthire_enterprise.services.jobs.employer_dashboard import EmployerDashboardService


def test_employer_dashboard_snapshot() -> None:
    svc = EmployerDashboardService()
    now = datetime(2026, 6, 1, tzinfo=timezone.utc)

    j1 = JobPosting(
        company_id="cmp_1",
        recruiter_id="rec_1",
        department="Engineering",
        title="Backend Engineer",
        description="Python and FastAPI distributed services.",
        location="Remote",
        status=JobStatus.PUBLISHED,
        views_count=100,
        applications_count=15,
        expires_at=now + timedelta(days=5),
    )
    j2 = JobPosting(
        company_id="cmp_1",
        recruiter_id="rec_1",
        department="Product",
        title="Product Manager",
        description="Lead roadmap for recruitment intelligence.",
        location="Austin, TX",
        status=JobStatus.DRAFT,
    )
    req = JobRequisition(
        company_id="cmp_1",
        department="Engineering",
        title="Backend Engineer",
        headcount=3,
        filled_count=1,
        hiring_manager_id="hm_1",
        status=JobStatus.APPROVED,
    )

    snap = svc.build_snapshot("cmp_1", [j1, j2], [req], now=now)
    assert snap.published_jobs == 1
    assert snap.draft_jobs == 1
    assert snap.total_views == 100
    assert snap.total_applications == 15
    assert snap.average_conversion_rate == 15.0
    assert snap.open_requisition_headcount == 2
    assert snap.expiring_soon_job_ids == (j1.id,)
    assert snap.jobs_by_department == {"Engineering": 1}
