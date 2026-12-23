"""Unit tests for HiringVelocityService."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from smarthire_enterprise.models.ats import JobApplication, StageHistoryEntry
from smarthire_enterprise.models.enums import ApplicationStage
from smarthire_enterprise.models.job import JobPosting
from smarthire_enterprise.services.analytics.velocity import HiringVelocityService


def test_hiring_velocity_and_percentiles() -> None:
    svc = HiringVelocityService()
    t0 = datetime(2026, 6, 1, tzinfo=timezone.utc)
    job = JobPosting(
        company_id="c1", recruiter_id="r1", title="Backend Eng",
        description="Build distributed APIs in Python and FastAPI.", location="Remote",
        published_at=t0 - timedelta(days=5),
    )
    app = JobApplication(
        job_id=job.id, candidate_id="cand_1", stage=ApplicationStage.HIRED,
        stage_history=[
            StageHistoryEntry(from_stage=None, to_stage=ApplicationStage.APPLIED, actor_id="cand_1", entered_at=t0),
            StageHistoryEntry(from_stage=ApplicationStage.APPLIED, to_stage=ApplicationStage.SCREENING, actor_id="r1", entered_at=t0 + timedelta(days=2)),
            StageHistoryEntry(from_stage=ApplicationStage.SCREENING, to_stage=ApplicationStage.HIRED, actor_id="r1", entered_at=t0 + timedelta(days=10)),
        ],
    )
    rep = svc.compute_velocity([app], {job.id: job})
    assert rep.hired_count == 1
    assert rep.time_to_hire_days_mean == 10.0
    assert rep.time_to_fill_days_mean == 15.0
    assert rep.stage_durations[0].stage == ApplicationStage.SCREENING
    assert rep.stage_durations[0].mean_hours == 192.0
