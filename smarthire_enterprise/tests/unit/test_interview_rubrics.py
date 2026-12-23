"""Unit tests for RubricService."""

from __future__ import annotations

from smarthire_enterprise.models.interview import CriterionScore, RubricCriterion
from smarthire_enterprise.services.interviews.rubrics import RubricService


def test_rubric_weighted_scoring_and_knockout() -> None:
    svc = RubricService()
    c1 = RubricCriterion(name="System Design", weight=2.0, max_score=5, is_knockout=True, min_passing_score=3)
    c2 = RubricCriterion(name="Communication", weight=1.0, max_score=5)
    rubric = svc.create_rubric("Senior Backend", criteria=[c1, c2])

    res_pass = svc.evaluate_scores(
        rubric.id,
        [
            CriterionScore(criterion_id=c1.id, criterion_name=c1.name, score=4),
            CriterionScore(criterion_id=c2.id, criterion_name=c2.name, score=5),
        ],
    )
    assert res_pass.knockout_triggered is False
    assert res_pass.weighted_percentage > 80.0

    res_ko = svc.evaluate_scores(
        rubric.id,
        [
            CriterionScore(criterion_id=c1.id, criterion_name=c1.name, score=2),
            CriterionScore(criterion_id=c2.id, criterion_name=c2.name, score=5),
        ],
    )
    assert res_ko.knockout_triggered is True
    assert res_ko.knockout_criteria == ("System Design",)
