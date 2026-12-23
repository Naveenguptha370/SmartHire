"""Unit tests for RecruiterMetricsService."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from smarthire_enterprise.models.ats import EmploymentOffer, JobApplication, StageHistoryEntry
from smarthire_enterprise.models.enums import ApplicationStage, JobStatus, OfferStatus
from smarthire_enterprise.models.job import JobPosting
from smarthire_enterprise.services.analytics.recruiter_metrics import RecruiterMetricsService


def test_recruiter_productivity_and_offer_acceptance() -> None:
    svc = RecruiterMetricsService()
    t0 = datetime(2026, 6, 1, tzinfo=timezone.utc)
    job = JobPosting(
        company_id="c1", recruiter_id="rec_1", title="Backend Eng",
        description="Build distributed APIs in Python and FastAPI.", location="Remote",
        status=JobStatus.PUBLISHED,
    )
    app = JobApplication(
        job_id=job.id, candidate_id="c1", stage=ApplicationStage.HIRED,
        stage_history=[
            StageHistoryEntry(from_stage=None, to_stage=ApplicationStage.APPLIED, actor_id="c1", entered_at=t0),
            StageHistoryEntry(from_stage=ApplicationStage.APPLIED, to_stage=ApplicationStage.SCREENING, actor_id="rec_1", entered_at=t0 + timedelta(hours=12)),
        ],
    )
    offer = EmploymentOffer(
        application_id=app.id, job_id=job.id, candidate_id="c1",
        base_salary=150000, start_date_iso="2026-08-01",
        expires_at=t0 + timedelta(days=7), status=OfferStatus.ACCEPTED,
    )

    reports = svc.compute_recruiter_metrics([job], [app], [offer])
    assert len(reports) == 1
    assert reports[0].hires_closed == 1
    assert reports[0].offer_acceptance_rate_pct == 100.0
    assert reports[0].avg_first_response_hours == 12.0
