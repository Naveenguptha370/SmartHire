"""Unit tests for ExecutiveAnalyticsService."""

from __future__ import annotations

from smarthire_enterprise.models.ats import JobApplication
from smarthire_enterprise.models.enums import ApplicationStage, JobStatus
from smarthire_enterprise.models.job import JobPosting
from smarthire_enterprise.services.analytics.executive_summary import ExecutiveAnalyticsService


def test_executive_kpi_snapshot() -> None:
    svc = ExecutiveAnalyticsService()
    job = JobPosting(
        company_id="c1", recruiter_id="r1", title="Staff Eng",
        description="Build distributed systems in Python.", location="Remote",
        status=JobStatus.PUBLISHED,
    )
    apps = [
        JobApplication(job_id=job.id, candidate_id="c1", source="referral", stage=ApplicationStage.HIRED),
        JobApplication(job_id=job.id, candidate_id="c2", source="linkedin", stage=ApplicationStage.HIRED),
    ]
    snap = svc.build_snapshot(
        period_label="2026-Q3",
        jobs=[job],
        applications=apps,
        previous_period_hires=1,
    )
    assert snap.period_label == "2026-Q3"
    assert snap.funnel.hired_count == 2
    assert snap.hire_volume_delta_pct == 100.0
    assert len(snap.recruiter_leaderboard) == 1
