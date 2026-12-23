"""Unit tests for SLABottleneckMonitor."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from smarthire_enterprise.models.ats import JobApplication
from smarthire_enterprise.models.enums import ApplicationStage
from smarthire_enterprise.services.ats.sla_monitor import SLABottleneckMonitor


def test_sla_breach_and_bottleneck_detection() -> None:
    monitor = SLABottleneckMonitor()
    now = datetime(2026, 7, 10, 12, 0, tzinfo=timezone.utc)

    a1 = JobApplication(
        job_id="j1", candidate_id="c1", stage=ApplicationStage.APPLIED,
        stage_entered_at=now - timedelta(hours=90),
    )
    a2 = JobApplication(
        job_id="j1", candidate_id="c2", stage=ApplicationStage.SCREENING,
        stage_entered_at=now - timedelta(hours=10),
    )

    alerts = monitor.scan_breaches([a1, a2], now=now)
    assert len(alerts) == 1
    assert alerts[0].application_id == a1.id
    assert alerts[0].severity == "CRITICAL"

    bottlenecks = monitor.detect_bottlenecks([a1, a2], now=now)
    assert bottlenecks[0].stage == ApplicationStage.APPLIED
    assert bottlenecks[0].breach_rate == 1.0
