"""Executive recruitment KPI aggregator with period-over-period comparisons."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.models.ats import EmploymentOffer, JobApplication
from smarthire_enterprise.models.job import JobPosting
from smarthire_enterprise.services.analytics.funnel import FunnelAnalyticsService, FunnelReport
from smarthire_enterprise.services.analytics.recruiter_metrics import (
    RecruiterMetricsService,
    RecruiterProductivityReport,
)
from smarthire_enterprise.services.analytics.sourcing import (
    ChannelAttribution,
    SourcingAnalyticsService,
)
from smarthire_enterprise.services.analytics.velocity import HiringVelocityService, VelocityReport


@dataclass(frozen=True, slots=True)
class ExecutiveKPISnapshot:
    """Unified executive recruitment analytics snapshot."""

    period_label: str
    funnel: FunnelReport
    velocity: VelocityReport
    top_channels: tuple[ChannelAttribution, ...]
    recruiter_leaderboard: tuple[RecruiterProductivityReport, ...]
    hire_volume_delta_pct: float | None


class ExecutiveAnalyticsService:
    """Combines funnel, velocity, sourcing, and recruiter analytics for leadership."""

    def __init__(self) -> None:
        self._funnel = FunnelAnalyticsService()
        self._velocity = HiringVelocityService()
        self._sourcing = SourcingAnalyticsService()
        self._recruiter = RecruiterMetricsService()

    def build_snapshot(
        self,
        *,
        period_label: str,
        jobs: list[JobPosting],
        applications: list[JobApplication],
        offers: list[EmploymentOffer] | None = None,
        channel_spend: dict[str, float] | None = None,
        previous_period_hires: int | None = None,
    ) -> ExecutiveKPISnapshot:
        """Build a unified executive KPI snapshot."""
        funnel = self._funnel.compute_funnel(applications)
        velocity = self._velocity.compute_velocity(applications, {j.id: j for j in jobs})
        channels = self._sourcing.analyze_channels(applications, channel_spend=channel_spend)
        recruiters = self._recruiter.compute_recruiter_metrics(jobs, applications, offers)

        delta_pct: float | None = None
        if previous_period_hires is not None:
            if previous_period_hires == 0:
                delta_pct = 100.0 if funnel.hired_count > 0 else 0.0
            else:
                delta_pct = round(
                    ((funnel.hired_count - previous_period_hires) / previous_period_hires) * 100.0,
                    2,
                )

        return ExecutiveKPISnapshot(
            period_label=period_label,
            funnel=funnel,
            velocity=velocity,
            top_channels=tuple(channels[:5]),
            recruiter_leaderboard=tuple(recruiters[:10]),
            hire_volume_delta_pct=delta_pct,
        )
