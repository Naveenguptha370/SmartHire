"""Unit tests for ATS domain models."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from smarthire_enterprise.models.ats import (
    EmploymentOffer,
    HiringPipeline,
    JobApplication,
    ScreeningQuestion,
    StageConfig,
)
from smarthire_enterprise.models.enums import ApplicationStage, OfferStatus


def test_ats_models_creation() -> None:
    pipe = HiringPipeline(
        name="Standard Engineering",
        is_default=True,
        stages=[
            StageConfig(stage=ApplicationStage.APPLIED, display_name="Applied", order_index=0),
            StageConfig(stage=ApplicationStage.HIRED, display_name="Hired", order_index=1, is_terminal=True),
        ],
    )
    assert pipe.id.startswith("pip_")

    app = JobApplication(job_id="job_1", candidate_id="cnd_1", pipeline_id=pipe.id, match_score=88.5)
    assert app.stage == ApplicationStage.APPLIED

    q = ScreeningQuestion(prompt="Are you authorized to work?", is_knockout=True, expected_answer="yes")
    assert q.is_knockout is True

    offer = EmploymentOffer(
        application_id=app.id,
        job_id="job_1",
        candidate_id="cnd_1",
        base_salary=165000,
        start_date_iso="2026-08-01",
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
    )
    assert offer.status == OfferStatus.DRAFT
