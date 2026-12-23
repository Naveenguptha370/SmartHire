"""Unit tests for InterviewCalibrationService."""

from __future__ import annotations

from smarthire_enterprise.models.interview import CriterionScore, InterviewScorecard
from smarthire_enterprise.services.interviews.calibration import InterviewCalibrationService


def test_calibration_and_inter_rater_agreement() -> None:
    svc = InterviewCalibrationService()
    cards = [
        InterviewScorecard(
            interview_id="i1", application_id="a1", interviewer_id="iv_lenient",
            rubric_id="r1", recommendation="STRONG_HIRE", submitted=True,
            scores=[CriterionScore(criterion_id="c1", criterion_name="Tech", score=5)],
        ),
        InterviewScorecard(
            interview_id="i2", application_id="a1", interviewer_id="iv_strict",
            rubric_id="r1", recommendation="NO_HIRE", submitted=True,
            scores=[CriterionScore(criterion_id="c1", criterion_name="Tech", score=2)],
        ),
        InterviewScorecard(
            interview_id="i3", application_id="a2", interviewer_id="iv_mid",
            rubric_id="r1", recommendation="HIRE", submitted=True,
            scores=[CriterionScore(criterion_id="c1", criterion_name="Tech", score=3)],
        ),
    ]
    reports = {r.interviewer_id: r for r in svc.analyze_cohort(cards)}
    assert reports["iv_lenient"].bias_tendency == "LENIENT"
    assert reports["iv_strict"].bias_tendency == "STRICT"
    assert reports["iv_mid"].bias_tendency == "CALIBRATED"
    assert svc.compute_inter_rater_agreement(cards) == 0.0
