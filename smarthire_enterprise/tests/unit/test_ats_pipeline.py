"""Unit tests for ATSPipelineEngine."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import ConflictError, WorkflowTransitionError
from smarthire_enterprise.models.enums import ApplicationStage
from smarthire_enterprise.services.ats.pipeline_engine import ATSPipelineEngine


def test_ats_submission_and_stage_transitions() -> None:
    engine = ATSPipelineEngine()
    app = engine.submit_application(job_id="job_1", candidate_id="cnd_1", match_score=91.0)
    assert app.stage == ApplicationStage.APPLIED
    assert len(app.stage_history) == 1

    with pytest.raises(ConflictError):
        engine.submit_application(job_id="job_1", candidate_id="cnd_1")

    engine.transition_stage(app.id, ApplicationStage.SCREENING, "rec_1", reason="Strong match")
    engine.transition_stage(app.id, ApplicationStage.HIRED, "rec_1", reason="Accepted offer")
    assert len(app.stage_history) == 3

    with pytest.raises(WorkflowTransitionError):
        engine.transition_stage(app.id, ApplicationStage.REJECTED, "rec_1")

    app2 = engine.submit_application(job_id="job_2", candidate_id="cnd_2")
    ok, fail = engine.bulk_transition([app2.id, app.id], ApplicationStage.SCREENING, "rec_1")
    assert ok == [app2.id]
    assert app.id in fail
