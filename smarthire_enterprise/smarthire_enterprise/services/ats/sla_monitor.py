"""ATS stage SLA monitoring, overdue escalation alerts, and bottleneck detection."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from smarthire_enterprise.models.ats import JobApplication
from smarthire_enterprise.models.enums import ApplicationStage


@dataclass(frozen=True, slots=True)
class SLABreachAlert:
    """Alert emitted when an application exceeds its stage SLA."""

    application_id: str
    job_id: str
    stage: ApplicationStage
    hours_in_stage: float
    sla_limit_hours: int
    overdue_hours: float
    severity: str


@dataclass(frozen=True, slots=True)
class PipelineBottleneck:
    """Aggregated SLA breach rate for a single pipeline stage."""

    stage: ApplicationStage
    total_in_stage: int
    breached_count: int
    breach_rate: float


class SLABottleneckMonitor:
    """Detects overdue applications and pipeline stage bottlenecks."""

    DEFAULT_SLAS: dict[ApplicationStage, int] = {
        ApplicationStage.APPLIED: 48,
        ApplicationStage.SCREENING: 72,
        ApplicationStage.ASSESSMENT: 96,
        ApplicationStage.PHONE_SCREEN: 96,
        ApplicationStage.TECHNICAL_INTERVIEW: 120,
        ApplicationStage.ONSITE_PANEL: 120,
        ApplicationStage.FINAL_REVIEW: 72,
        ApplicationStage.OFFER_EXTENDED: 120,
    }

    def __init__(self, stage_slas: dict[ApplicationStage, int] | None = None) -> None:
        self._slas = stage_slas or dict(self.DEFAULT_SLAS)

    def scan_breaches(
        self,
        applications: list[JobApplication],
        *,
        now: datetime | None = None,
    ) -> list[SLABreachAlert]:
        """Return all active applications exceeding their stage SLA."""
        ts = now or datetime.now(timezone.utc)
        alerts: list[SLABreachAlert] = []
        for app in applications:
            if app.is_deleted or app.stage not in self._slas:
                continue
            limit = self._slas[app.stage]
            entered = (
                app.stage_entered_at.replace(tzinfo=timezone.utc)
                if app.stage_entered_at.tzinfo is None
                else app.stage_entered_at
            )
            hours = (ts - entered).total_seconds() / 3600.0
            if hours > limit:
                overdue = round(hours - limit, 2)
                severity = "CRITICAL" if overdue >= limit * 0.5 else "WARNING"
                alerts.append(
                    SLABreachAlert(
                        application_id=app.id,
                        job_id=app.job_id,
                        stage=app.stage,
                        hours_in_stage=round(hours, 2),
                        sla_limit_hours=limit,
                        overdue_hours=overdue,
                        severity=severity,
                    )
                )
        alerts.sort(key=lambda a: a.overdue_hours, reverse=True)
        return alerts

    def detect_bottlenecks(
        self,
        applications: list[JobApplication],
        *,
        now: datetime | None = None,
    ) -> list[PipelineBottleneck]:
        """Summarize SLA breach rates per active stage, sorted worst-first."""
        breached_ids = {a.application_id for a in self.scan_breaches(applications, now=now)}
        totals: dict[ApplicationStage, int] = {}
        breached: dict[ApplicationStage, int] = {}

        for app in applications:
            if app.is_deleted or app.stage not in self._slas:
                continue
            totals[app.stage] = totals.get(app.stage, 0) + 1
            if app.id in breached_ids:
                breached[app.stage] = breached.get(app.stage, 0) + 1

        bottlenecks = [
            PipelineBottleneck(
                stage=stage,
                total_in_stage=total,
                breached_count=breached.get(stage, 0),
                breach_rate=round(breached.get(stage, 0) / total, 3),
            )
            for stage, total in totals.items()
        ]
        bottlenecks.sort(key=lambda b: b.breach_rate, reverse=True)
        return bottlenecks
