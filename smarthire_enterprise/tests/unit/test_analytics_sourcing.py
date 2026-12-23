"""Unit tests for SourcingAnalyticsService."""

from __future__ import annotations

from smarthire_enterprise.models.ats import JobApplication
from smarthire_enterprise.models.enums import ApplicationStage
from smarthire_enterprise.services.analytics.sourcing import SourcingAnalyticsService


def test_sourcing_channel_attribution_and_cph() -> None:
    svc = SourcingAnalyticsService()
    apps = [
        JobApplication(job_id="j1", candidate_id="c1", source="referral", match_score=90.0, stage=ApplicationStage.HIRED),
        JobApplication(job_id="j1", candidate_id="c2", source="linkedin", match_score=75.0, stage=ApplicationStage.SCREENING),
        JobApplication(job_id="j1", candidate_id="c3", source="linkedin", match_score=60.0, stage=ApplicationStage.REJECTED),
    ]
    report = svc.analyze_channels(apps, channel_spend={"referral": 2000.0, "linkedin": 5000.0})
    by_src = {r.source: r for r in report}

    assert by_src["referral"].hires == 1
    assert by_src["referral"].cost_per_hire == 2000.0
    assert by_src["linkedin"].applications == 2
    assert by_src["linkedin"].cost_per_hire is None
