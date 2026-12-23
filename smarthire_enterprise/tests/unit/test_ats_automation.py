"""Unit tests for ATSAutomationEngine."""

from __future__ import annotations

from smarthire_enterprise.models.enums import ApplicationStage
from smarthire_enterprise.services.ats.automation_rules import (
    ATSAutomationEngine,
    AutomationRule,
)
from smarthire_enterprise.services.ats.pipeline_engine import ATSPipelineEngine


def test_automation_auto_advance_and_knockout_reject() -> None:
    pipe = ATSPipelineEngine()
    auto = ATSAutomationEngine(pipe)

    auto.add_rule(
        AutomationRule(
            name="Auto-Reject Knockout",
            trigger_stage=ApplicationStage.APPLIED,
            on_knockout_failed=True,
            target_stage=ApplicationStage.REJECTED,
            add_tags=("knockout",),
            reason="Failed screening knockout",
        )
    )
    auto.add_rule(
        AutomationRule(
            name="Fast-Track High Match",
            trigger_stage=ApplicationStage.APPLIED,
            min_match_score=85.0,
            on_knockout_failed=False,
            target_stage=ApplicationStage.SCREENING,
            add_tags=("fast_track",),
        )
    )

    app_good = pipe.submit_application(job_id="j1", candidate_id="c1", match_score=92.0)
    app_ko = pipe.submit_application(job_id="j1", candidate_id="c2", match_score=95.0)
    app_ko.knockout_failed = True

    auto.evaluate(app_good)
    auto.evaluate(app_ko)

    assert app_good.stage == ApplicationStage.SCREENING
    assert "fast_track" in app_good.tags
    assert app_ko.stage == ApplicationStage.REJECTED
    assert "knockout" in app_ko.tags
    assert len(auto.get_executions()) == 2
