"""Unit tests for ScreeningQuestionnaireService."""

from __future__ import annotations

from smarthire_enterprise.models.ats import JobApplication, ScreeningAnswer, ScreeningQuestion
from smarthire_enterprise.services.ats.screening import ScreeningQuestionnaireService


def test_screening_knockout_and_numeric_scoring() -> None:
    svc = ScreeningQuestionnaireService()
    q1 = ScreeningQuestion(prompt="Work authorization?", question_type="boolean", is_knockout=True, expected_answer="yes", weight=2.0)
    q2 = ScreeningQuestion(prompt="Years of Python?", question_type="numeric", is_knockout=False, expected_answer="3", weight=1.0)

    app1 = JobApplication(job_id="j1", candidate_id="c1")
    res1 = svc.apply_to_application(
        app1,
        [q1, q2],
        [ScreeningAnswer(question_id=q1.id, answer_value="yes"), ScreeningAnswer(question_id=q2.id, answer_value="5")],
    )
    assert res1.knockout_failed is False
    assert res1.score_percentage == 100.0

    app2 = JobApplication(job_id="j1", candidate_id="c2")
    res2 = svc.apply_to_application(
        app2,
        [q1, q2],
        [ScreeningAnswer(question_id=q1.id, answer_value="no"), ScreeningAnswer(question_id=q2.id, answer_value="5")],
    )
    assert res2.knockout_failed is True
    assert app2.knockout_failed is True
    assert q1.id in res2.failed_knockout_ids
