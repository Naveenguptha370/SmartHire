"""Unit tests for FunnelAnalyticsService."""

from __future__ import annotations

from smarthire_enterprise.models.ats import JobApplication, StageHistoryEntry
from smarthire_enterprise.models.enums import ApplicationStage
from smarthire_enterprise.services.analytics.funnel import FunnelAnalyticsService


def test_funnel_conversion_and_rejection_reasons() -> None:
    svc = FunnelAnalyticsService()
    a1 = JobApplication(
        job_id="j1", candidate_id="c1", stage=ApplicationStage.HIRED,
        stage_history=[
            StageHistoryEntry(from_stage=None, to_stage=ApplicationStage.APPLIED, actor_id="c1"),
            StageHistoryEntry(from_stage=ApplicationStage.APPLIED, to_stage=ApplicationStage.SCREENING, actor_id="r1"),
            StageHistoryEntry(from_stage=ApplicationStage.SCREENING, to_stage=ApplicationStage.HIRED, actor_id="r1"),
        ],
    )
    a2 = JobApplication(
        job_id="j1", candidate_id="c2", stage=ApplicationStage.REJECTED,
        rejection_reason="Missing Kubernetes",
        stage_history=[
            StageHistoryEntry(from_stage=None, to_stage=ApplicationStage.APPLIED, actor_id="c2"),
            StageHistoryEntry(from_stage=ApplicationStage.APPLIED, to_stage=ApplicationStage.SCREENING, actor_id="r1"),
            StageHistoryEntry(from_stage=ApplicationStage.SCREENING, to_stage=ApplicationStage.REJECTED, actor_id="r1"),
        ],
    )
    a3 = JobApplication(
        job_id="j1", candidate_id="c3", stage=ApplicationStage.APPLIED,
        stage_history=[
            StageHistoryEntry(from_stage=None, to_stage=ApplicationStage.APPLIED, actor_id="c3"),
        ],
    )

    rep = svc.compute_funnel(
        [a1, a2, a3],
        stage_sequence=(ApplicationStage.APPLIED, ApplicationStage.SCREENING, ApplicationStage.HIRED),
    )
    assert rep.total_applications == 3
    assert rep.hired_count == 1
    assert rep.stages[1].reached_count == 2
    assert rep.stages[1].drop_off_from_previous == 1
    assert rep.top_rejection_reasons == {"Missing Kubernetes": 1}
