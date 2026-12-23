"""Unit tests for interview scheduling and evaluation models."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from smarthire_enterprise.models.enums import InterviewMode
from smarthire_enterprise.models.interview import (
    AvailabilitySlot,
    CriterionScore,
    InterviewRubric,
    InterviewScorecard,
    InterviewSession,
    RubricCriterion,
)


def test_interview_session_and_scorecard_models() -> None:
    start = datetime(2026, 7, 1, 14, 0, tzinfo=timezone.utc)
    end = start + timedelta(minutes=45)

    slot = AvailabilitySlot(owner_id="u1", start_utc=start, end_utc=end)
    assert slot.id.startswith("slt_")

    session = InterviewSession(
        application_id="app_1",
        job_id="job_1",
        candidate_id="cnd_1",
        interviewer_ids=["ivr_1", "ivr_2"],
        mode=InterviewMode.VIDEO,
        scheduled_start_utc=start,
        scheduled_end_utc=end,
    )
    assert session.duration_minutes == 45

    rubric = InterviewRubric(
        name="Backend System Design",
        criteria=[RubricCriterion(name="Architecture", weight=2.0, max_score=5)],
    )
    card = InterviewScorecard(
        interview_id=session.id,
        application_id="app_1",
        interviewer_id="ivr_1",
        rubric_id=rubric.id,
        scores=[CriterionScore(criterion_id=rubric.criteria[0].id, criterion_name="Architecture", score=4)],
        recommendation="STRONG_HIRE",
    )
    assert card.recommendation == "STRONG_HIRE"

    with pytest.raises(ValueError, match="end_utc must be after start_utc"):
        AvailabilitySlot(owner_id="u1", start_utc=end, end_utc=start)
