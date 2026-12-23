"""Recruiter productivity, offer acceptance rate, and response-time metrics."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timezone

from smarthire_enterprise.models.ats import EmploymentOffer, JobApplication
from smarthire_enterprise.models.enums import ApplicationStage, JobStatus, OfferStatus
from smarthire_enterprise.models.job import JobPosting


@dataclass(frozen=True, slots=True)
class RecruiterProductivityReport:
    """Performance metrics for an individual recruiter."""

    recruiter_id: str
    active_jobs_owned: int
    total_applications_managed: int
    hires_closed: int
    offers_extended: int
    offers_accepted: int
    offer_acceptance_rate_pct: float
    avg_first_response_hours: float


class RecruiterMetricsService:
    """Aggregates recruiter throughput, response SLA, and offer acceptance rates."""

    @staticmethod
    def _utc(dt):
        return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt

    def compute_recruiter_metrics(
        self,
        jobs: list[JobPosting],
        applications: list[JobApplication],
        offers: list[EmploymentOffer] | None = None,
    ) -> list[RecruiterProductivityReport]:
        """Compute productivity reports grouped by recruiter_id."""
        jobs_by_id = {j.id: j for j in jobs if not j.is_deleted}
        recruiter_ids = sorted({j.recruiter_id for j in jobs_by_id.values()})

        apps_by_rec: dict[str, list[JobApplication]] = {r: [] for r in recruiter_ids}
        for app in applications:
            if app.is_deleted:
                continue
            job = jobs_by_id.get(app.job_id)
            if job:
                apps_by_rec.setdefault(job.recruiter_id, []).append(app)

        offers_by_rec: dict[str, list[EmploymentOffer]] = {r: [] for r in recruiter_ids}
        for off in offers or []:
            job = jobs_by_id.get(off.job_id)
            if job:
                offers_by_rec.setdefault(job.recruiter_id, []).append(off)

        reports: list[RecruiterProductivityReport] = []
        for rec_id in recruiter_ids:
            rec_jobs = [j for j in jobs_by_id.values() if j.recruiter_id == rec_id]
            active_jobs = sum(1 for j in rec_jobs if j.status == JobStatus.PUBLISHED)
            rec_apps = apps_by_rec.get(rec_id, [])
            hires = sum(1 for a in rec_apps if a.stage == ApplicationStage.HIRED)

            response_hours: list[float] = []
            for a in rec_apps:
                hist = sorted(a.stage_history, key=lambda h: self._utc(h.entered_at))
                if len(hist) >= 2:
                    delta_h = (self._utc(hist[1].entered_at) - self._utc(hist[0].entered_at)).total_seconds() / 3600.0
                    if delta_h >= 0:
                        response_hours.append(delta_h)

            rec_offers = offers_by_rec.get(rec_id, [])
            extended = sum(
                1
                for o in rec_offers
                if o.status in {OfferStatus.EXTENDED, OfferStatus.ACCEPTED, OfferStatus.DECLINED}
            )
            accepted = sum(1 for o in rec_offers if o.status == OfferStatus.ACCEPTED)
            acc_rate = round((accepted / extended) * 100.0, 2) if extended > 0 else 0.0
            avg_resp = round(sum(response_hours) / len(response_hours), 2) if response_hours else 0.0

            reports.append(
                RecruiterProductivityReport(
                    recruiter_id=rec_id,
                    active_jobs_owned=active_jobs,
                    total_applications_managed=len(rec_apps),
                    hires_closed=hires,
                    offers_extended=extended,
                    offers_accepted=accepted,
                    offer_acceptance_rate_pct=acc_rate,
                    avg_first_response_hours=avg_resp,
                )
            )
        reports.sort(key=lambda r: (r.hires_closed, r.offer_acceptance_rate_pct), reverse=True)
        return reports
