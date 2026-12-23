"""Source-of-hire attribution, channel ROI, and cost-per-hire analytics."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.models.ats import JobApplication
from smarthire_enterprise.models.enums import ApplicationStage


@dataclass(frozen=True, slots=True)
class ChannelAttribution:
    """Recruitment performance metrics for a single sourcing channel."""

    source: str
    applications: int
    shortlisted: int
    hires: int
    avg_match_score: float
    hire_conversion_pct: float
    total_spend: float
    cost_per_hire: float | None


class SourcingAnalyticsService:
    """Analyzes candidate sourcing channels, quality, and ROI."""

    SHORTLIST_STAGES: frozenset[ApplicationStage] = frozenset(
        {
            ApplicationStage.SCREENING,
            ApplicationStage.PHONE_SCREEN,
            ApplicationStage.TECHNICAL_INTERVIEW,
            ApplicationStage.ONSITE_PANEL,
            ApplicationStage.FINAL_REVIEW,
            ApplicationStage.OFFER_EXTENDED,
            ApplicationStage.HIRED,
        }
    )

    def analyze_channels(
        self,
        applications: list[JobApplication],
        *,
        channel_spend: dict[str, float] | None = None,
    ) -> list[ChannelAttribution]:
        """Compute per-channel volume, shortlist rate, hire conversion, and cost-per-hire."""
        spend_map = {k.strip().lower(): v for k, v in (channel_spend or {}).items()}
        grouped: dict[str, list[JobApplication]] = {}

        for app in applications:
            if app.is_deleted:
                continue
            src = (app.source or "direct").strip().lower()
            grouped.setdefault(src, []).append(app)

        results: list[ChannelAttribution] = []
        for src, apps in grouped.items():
            total = len(apps)
            shortlisted = sum(
                1
                for a in apps
                if a.stage in self.SHORTLIST_STAGES
                or any(h.to_stage in self.SHORTLIST_STAGES for h in a.stage_history)
            )
            hires = sum(1 for a in apps if a.stage == ApplicationStage.HIRED)
            avg_match = round(sum(a.match_score for a in apps) / total, 2) if total else 0.0
            hire_pct = round((hires / total) * 100.0, 2) if total else 0.0
            spend = float(spend_map.get(src, 0.0))
            cph = round(spend / hires, 2) if (spend > 0 and hires > 0) else None

            results.append(
                ChannelAttribution(
                    source=src,
                    applications=total,
                    shortlisted=shortlisted,
                    hires=hires,
                    avg_match_score=avg_match,
                    hire_conversion_pct=hire_pct,
                    total_spend=spend,
                    cost_per_hire=cph,
                )
            )

        results.sort(key=lambda c: (c.hires, c.avg_match_score), reverse=True)
        return results
