"""Unit tests for JobLifecycleService."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from smarthire_enterprise.core.exceptions import WorkflowTransitionError
from smarthire_enterprise.models.enums import JobStatus
from smarthire_enterprise.models.job import JobPosting
from smarthire_enterprise.services.jobs.lifecycle import JobLifecycleService


def test_job_publish_expire_renew_and_conversion() -> None:
    svc = JobLifecycleService()
    now = datetime(2026, 6, 1, tzinfo=timezone.utc)
    job = JobPosting(
        company_id="cmp_1",
        recruiter_id="rec_1",
        title="Platform Engineer",
        description="Build reliable cloud infrastructure and developer tooling.",
        location="Remote",
    )

    svc.publish(job, ttl_days=30, now=now)
    assert job.status == JobStatus.PUBLISHED
    assert job.slug.startswith("platform-engineer-")

    svc.record_view(job, viewer_id="u1", source="search")
    svc.record_view(job, viewer_id="u2", source="linkedin")
    job.applications_count = 1
    assert svc.compute_conversion_rate(job) == 50.0

    expired = svc.expire_stale_jobs([job], now=now + timedelta(days=31))
    assert len(expired) == 1
    assert job.status == JobStatus.CLOSED

    svc.renew(job, extra_days=15, now=now + timedelta(days=32))
    assert job.status == JobStatus.PUBLISHED

    with pytest.raises(WorkflowTransitionError):
        svc.transition(job, JobStatus.DRAFT)
