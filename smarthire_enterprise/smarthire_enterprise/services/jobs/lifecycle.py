"""Job posting lifecycle state machine, expiration, renewal, and view conversion tracking."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from smarthire_enterprise.core.exceptions import WorkflowTransitionError
from smarthire_enterprise.models.enums import JobStatus
from smarthire_enterprise.models.job import JobPosting, JobViewEvent
from smarthire_enterprise.services.jobs.syndication import JobSyndicationService


class JobLifecycleService:
    """Manages JobPosting publishing, pausing, expiration, renewal, and view tracking."""

    ALLOWED_TRANSITIONS: dict[JobStatus, set[JobStatus]] = {
        JobStatus.DRAFT: {JobStatus.PENDING_APPROVAL, JobStatus.PUBLISHED, JobStatus.ARCHIVED},
        JobStatus.PENDING_APPROVAL: {JobStatus.APPROVED, JobStatus.DRAFT, JobStatus.ARCHIVED},
        JobStatus.APPROVED: {JobStatus.PUBLISHED, JobStatus.ARCHIVED},
        JobStatus.PUBLISHED: {JobStatus.PAUSED, JobStatus.CLOSED, JobStatus.FILLED, JobStatus.FLAGGED},
        JobStatus.PAUSED: {JobStatus.PUBLISHED, JobStatus.CLOSED, JobStatus.ARCHIVED},
        JobStatus.CLOSED: {JobStatus.PUBLISHED, JobStatus.ARCHIVED},
        JobStatus.FILLED: {JobStatus.ARCHIVED},
        JobStatus.FLAGGED: {JobStatus.PUBLISHED, JobStatus.ARCHIVED},
        JobStatus.ARCHIVED: {JobStatus.DRAFT},
    }

    def __init__(self) -> None:
        self._views: list[JobViewEvent] = []

    def transition(self, job: JobPosting, target: JobStatus) -> JobPosting:
        """Transition a JobPosting to a target status if permitted."""
        allowed = self.ALLOWED_TRANSITIONS.get(job.status, set())
        if target not in allowed:
            raise WorkflowTransitionError(
                f"Illegal job transition from {job.status.value} to {target.value}"
            )
        job.status = target
        job.bump_version()
        job.touch()
        return job

    def publish(
        self,
        job: JobPosting,
        *,
        ttl_days: int = 45,
        now: datetime | None = None,
    ) -> JobPosting:
        """Publish a job posting, assign SEO slug, and set expiration window."""
        ts = now or datetime.now(timezone.utc)
        self.transition(job, JobStatus.PUBLISHED)
        job.published_at = job.published_at or ts
        job.expires_at = ts + timedelta(days=ttl_days)
        if not job.slug:
            job.slug = JobSyndicationService.generate_seo_slug(job.title, job.id)
        return job

    def renew(
        self,
        job: JobPosting,
        *,
        extra_days: int = 30,
        now: datetime | None = None,
    ) -> JobPosting:
        """Extend expiration date for a published or closed job and ensure it is PUBLISHED."""
        ts = now or datetime.now(timezone.utc)
        if job.status == JobStatus.CLOSED:
            self.transition(job, JobStatus.PUBLISHED)
        elif job.status != JobStatus.PUBLISHED:
            raise WorkflowTransitionError("Only PUBLISHED or CLOSED jobs can be renewed")
        base = max(ts, job.expires_at) if job.expires_at else ts
        job.expires_at = base + timedelta(days=extra_days)
        job.bump_version()
        job.touch()
        return job

    def expire_stale_jobs(
        self,
        jobs: list[JobPosting],
        *,
        now: datetime | None = None,
    ) -> list[JobPosting]:
        """Auto-close all PUBLISHED jobs whose expires_at timestamp has passed."""
        ts = now or datetime.now(timezone.utc)
        expired: list[JobPosting] = []
        for job in jobs:
            if job.status == JobStatus.PUBLISHED and job.expires_at and job.expires_at <= ts:
                self.transition(job, JobStatus.CLOSED)
                expired.append(job)
        return expired

    def record_view(
        self,
        job: JobPosting,
        *,
        viewer_id: str | None = None,
        source: str = "direct",
    ) -> JobViewEvent:
        """Increment job view counter and emit a JobViewEvent."""
        job.views_count += 1
        event = JobViewEvent(job_id=job.id, viewer_id=viewer_id, source=source, tenant_id=job.tenant_id)
        self._views.append(event)
        return event

    @staticmethod
    def compute_conversion_rate(job: JobPosting) -> float:
        """Return view-to-application conversion percentage in [0.0, 100.0]."""
        if job.views_count <= 0:
            return 0.0
        return round(min(100.0, (job.applications_count / job.views_count) * 100.0), 2)
