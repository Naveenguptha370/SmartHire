"""Unit tests for QuestionBankService and AssessmentEvaluatorService."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from smarthire_enterprise.core.exceptions import WorkflowTransitionError
from smarthire_enterprise.services.assessments.evaluator import AssessmentEvaluatorService
from smarthire_enterprise.services.assessments.question_bank import QuestionBankService


def test_assessment_creation_grading_and_time_limit() -> None:
    bank = QuestionBankService()
    questions = bank.build_assessment_set(("python", "sql"), max_questions=5)
    assert len(questions) >= 4

    evaluator = AssessmentEvaluatorService()
    t0 = datetime(2026, 7, 1, 10, 0, tzinfo=timezone.utc)
    sess = evaluator.create_session(candidate_id="c1", job_id="j1", questions=questions, time_limit_minutes=30)
    evaluator.start_session(sess.id, now=t0)

    answers = {}
    for q in questions:
        if q.question_type == "mcq":
            answers[q.id] = q.correct_option
        else:
            answers[q.id] = " ".join(q.rubric_keywords)

    res = evaluator.submit_and_grade(sess.id, answers, now=t0 + timedelta(minutes=20))
    assert res.percentage == 100.0
    assert res.passed is True
    assert res.integrity_flag is False

    sess2 = evaluator.create_session(candidate_id="c2", job_id="j1", questions=questions, time_limit_minutes=10)
    evaluator.start_session(sess2.id, now=t0)
    with pytest.raises(WorkflowTransitionError, match="time limit"):
        evaluator.submit_and_grade(sess2.id, answers, now=t0 + timedelta(minutes=15))
