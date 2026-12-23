"""Stage-by-stage recruitment funnel conversion and drop-off analytics."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from smarthire_enterprise.models.ats import JobApplication
from smarthire_enterprise.models.enums import ApplicationStage


@dataclass(frozen=True, slots=True)
class StageFunnelMetric:
    """Conversion and drop-off metrics for a single funnel stage."""

    stage: ApplicationStage
    reached_count: int
    conversion_from_previous_pct: float
    cumulative_conversion_pct: float
    drop_off_from_previous: int


@dataclass(frozen=True, slots=True)
class FunnelReport:
    """Complete hiring funnel breakdown."""

    total_applications: int
    hired_count: int
    overall_hire_rate_pct: float
    stages: tuple[StageFunnelMetric, ...]
    top_rejection_reasons: dict[str, int]


class FunnelAnalyticsService:
    """Computes hiring funnel conversion rates and rejection distributions."""

    DEFAULT_SEQUENCE: tuple[ApplicationStage, ...] = (
        ApplicationStage.APPLIED,
        ApplicationStage.SCREENING,
        ApplicationStage.PHONE_SCREEN,
        ApplicationStage.TECHNICAL_INTERVIEW,
        ApplicationStage.FINAL_REVIEW,
        ApplicationStage.OFFER_EXTENDED,
        ApplicationStage.HIRED,
    )

    def compute_funnel(
        self,
        applications: list[JobApplication],
        *,
        stage_sequence: tuple[ApplicationStage, ...] | None = None,
    ) -> FunnelReport:
        """Compute stage-by-stage funnel metrics across a set of applications."""
        seq = stage_sequence or self.DEFAULT_SEQUENCE
        active_apps = [a for a in applications if not a.is_deleted]
        total = len(active_apps)

        reached_counts: dict[ApplicationStage, int] = {s: 0 for s in seq}
        rejection_reasons: Counter[str] = Counter()

        for app in active_apps:
            visited = {entry.to_stage for entry in app.stage_history}
            visited.add(app.stage)
            for s in seq:
                if s in visited:
                    reached_counts[s] += 1
            if app.stage == ApplicationStage.REJECTED:
                reason = app.rejection_reason.strip() or "Unspecified"
                rejection_reasons[reason] += 1

        metrics: list[StageFunnelMetric] = []
        prev_count = total
        for idx, stage in enumerate(seq):
            count = reached_counts[stage]
            if idx == 0:
                step_conv = 100.0 if total > 0 else 0.0
                drop_off = 0
            else:
                step_conv = round((count / prev_count) * 100.0, 2) if prev_count > 0 else 0.0
                drop_off = max(0, prev_count - count)
            cum_conv = round((count / total) * 100.0, 2) if total > 0 else 0.0
            metrics.append(
                StageFunnelMetric(
                    stage=stage,
                    reached_count=count,
                    conversion_from_previous_pct=step_conv,
                    cumulative_conversion_pct=cum_conv,
                    drop_off_from_previous=drop_off,
                )
            )
            prev_count = count

        hired = sum(1 for a in active_apps if a.stage == ApplicationStage.HIRED)
        hire_rate = round((hired / total) * 100.0, 2) if total > 0 else 0.0

        return FunnelReport(
            total_applications=total,
            hired_count=hired,
            overall_hire_rate_pct=hire_rate,
            stages=tuple(metrics),
            top_rejection_reasons=dict(rejection_reasons.most_common(10)),
        )
