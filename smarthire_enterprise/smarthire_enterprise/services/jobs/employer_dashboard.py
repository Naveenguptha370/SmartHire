"""Employer dashboard KPI aggregator across jobs, departments, and requisitions."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from smarthire_enterprise.models.enums import JobStatus
from smarthire_enterprise.models.job import JobPosting, JobRequisition
from smarthire_enterprise.services.jobs.lifecycle import JobLifecycleService


@dataclass(frozen=True, slots=True)
class JobPerformanceMetric:
    """Per-job conversion and visibility summary."""

    job_id: str
    title: str
    department: str
    views: int
    applications: int
    conversion_rate: float


@dataclass(frozen=True, slots=True)
class EmployerDashboardSnapshot:
    """Aggregated employer recruitment dashboard KPIs."""

    company_id: str
    published_jobs: int
    draft_jobs: int
    closed_or_filled_jobs: int
    total_views: int
    total_applications: int
    average_conversion_rate: float
    open_requisition_headcount: int
    jobs_by_department: dict[str, int]
    top_performing_jobs: tuple[JobPerformanceMetric, ...]
    expiring_soon_job_ids: tuple[str, ...]


class EmployerDashboardService:
    """Computes real-time employer dashboard metrics from job and requisition state."""

    def build_snapshot(
        self,
        company_id: str,
        jobs: list[JobPosting],
        requisitions: list[JobRequisition] | None = None,
        *,
        expiring_within_days: int = 7,
        now: datetime | None = None,
    ) -> EmployerDashboardSnapshot:
        """Aggregate KPIs for a single employer company."""
        ts = now or datetime.now(timezone.utc)
        cutoff = ts + timedelta(days=expiring_within_days)
        company_jobs = [j for j in jobs if j.company_id == company_id and not j.is_deleted]

        published = [j for j in company_jobs if j.status == JobStatus.PUBLISHED]
        drafts = [j for j in company_jobs if j.status == JobStatus.DRAFT]
        closed = [j for j in company_jobs if j.status in {JobStatus.CLOSED, JobStatus.FILLED}]

        total_views = sum(j.views_count for j in company_jobs)
        total_apps = sum(j.applications_count for j in company_jobs)
        avg_conv = round(min(100.0, (total_apps / total_views) * 100.0), 2) if total_views > 0 else 0.0

        dept_counts = dict(Counter(j.department for j in published))

        perf = [
            JobPerformanceMetric(
                job_id=j.id,
                title=j.title,
                department=j.department,
                views=j.views_count,
                applications=j.applications_count,
                conversion_rate=JobLifecycleService.compute_conversion_rate(j),
            )
            for j in published
        ]
        perf.sort(key=lambda m: (m.applications, m.conversion_rate), reverse=True)

        expiring_soon = tuple(
            j.id
            for j in published
            if j.expires_at is not None and ts < j.expires_at <= cutoff
        )

        open_hc = 0
        if requisitions:
            open_hc = sum(
                r.remaining_headcount
                for r in requisitions
                if r.company_id == company_id
                and r.status in {JobStatus.APPROVED, JobStatus.PUBLISHED}
            )

        return EmployerDashboardSnapshot(
            company_id=company_id,
            published_jobs=len(published),
            draft_jobs=len(drafts),
            closed_or_filled_jobs=len(closed),
            total_views=total_views,
            total_applications=total_apps,
            average_conversion_rate=avg_conv,
            open_requisition_headcount=open_hc,
            jobs_by_department=dept_counts,
            top_performing_jobs=tuple(perf[:5]),
            expiring_soon_job_ids=expiring_soon,
        )
