"""Unit tests for DataRetentionService."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from smarthire_enterprise.models.ats import JobApplication
from smarthire_enterprise.services.enterprise.retention import (
    DataRetentionService,
    RetentionPolicy,
)


def test_retention_sweep_with_legal_hold() -> None:
    svc = DataRetentionService()
    svc.set_policy(RetentionPolicy(tenant_id="t1", entity_type="application", retain_days=365, action="ARCHIVE"))

    now = datetime(2026, 7, 1, tzinfo=timezone.utc)
    old_app = JobApplication(job_id="j1", candidate_id="c1", tenant_id="t1", updated_at=now - timedelta(days=400))
    held_app = JobApplication(job_id="j1", candidate_id="c2", tenant_id="t1", updated_at=now - timedelta(days=400))
    fresh_app = JobApplication(job_id="j1", candidate_id="c3", tenant_id="t1", updated_at=now - timedelta(days=30))

    svc.place_legal_hold(held_app.id)
    report = svc.sweep_applications("t1", [old_app, held_app, fresh_app], now=now)

    assert report.affected_ids == (old_app.id,)
    assert report.skipped_legal_hold_ids == (held_app.id,)
    assert old_app.is_deleted is True
    assert held_app.is_deleted is False
