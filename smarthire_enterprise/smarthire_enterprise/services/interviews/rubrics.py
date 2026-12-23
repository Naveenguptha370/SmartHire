"""Structured interview rubric builder, question bank, and weighted scoring."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.core.exceptions import NotFoundError, ValidationError
from smarthire_enterprise.models.interview import CriterionScore, InterviewRubric, RubricCriterion


@dataclass(frozen=True, slots=True)
class RubricEvaluationResult:
    """Weighted rubric score and knockout check result."""

    rubric_id: str
    weighted_percentage: float
    knockout_triggered: bool
    knockout_criteria: tuple[str, ...]


class RubricService:
    """Manages structured interview rubrics and evaluates criterion scores."""

    def __init__(self) -> None:
        self._rubrics: dict[str, InterviewRubric] = {}

    def create_rubric(
        self,
        name: str,
        *,
        role_family: str = "Engineering",
        criteria: list[RubricCriterion] | None = None,
        sample_questions: list[str] | None = None,
        tenant_id: str = "default",
    ) -> InterviewRubric:
        """Create and store a structured interview rubric."""
        rubric = InterviewRubric(
            name=name.strip(),
            role_family=role_family,
            criteria=criteria or [],
            sample_questions=sample_questions or [],
            tenant_id=tenant_id,
        )
        self._rubrics[rubric.id] = rubric
        return rubric

    def get_rubric(self, rubric_id: str) -> InterviewRubric:
        """Retrieve a rubric by ID."""
        if rubric_id not in self._rubrics:
            raise NotFoundError(f"InterviewRubric {rubric_id} not found")
        return self._rubrics[rubric_id]

    def add_criterion(self, rubric_id: str, criterion: RubricCriterion) -> InterviewRubric:
        """Append a weighted criterion to an existing rubric."""
        rubric = self.get_rubric(rubric_id)
        rubric.criteria.append(criterion)
        rubric.touch()
        return rubric

    def evaluate_scores(
        self,
        rubric_id: str,
        scores: list[CriterionScore],
    ) -> RubricEvaluationResult:
        """Compute weighted percentage in [0, 100] and check knockout thresholds."""
        rubric = self.get_rubric(rubric_id)
        if not rubric.criteria:
            raise ValidationError("Rubric has no criteria defined")

        score_map = {s.criterion_id: s for s in scores}
        total_weight = 0.0
        weighted_sum = 0.0
        knockouts: list[str] = []

        for crit in rubric.criteria:
            cs = score_map.get(crit.id)
            if cs is None:
                continue
            if cs.score > crit.max_score:
                raise ValidationError(
                    f"Score {cs.score} exceeds max_score {crit.max_score} for {crit.name}"
                )
            if crit.is_knockout and cs.score < crit.min_passing_score:
                knockouts.append(crit.name)
            normalized = cs.score / crit.max_score
            weighted_sum += normalized * crit.weight
            total_weight += crit.weight

        pct = round((weighted_sum / total_weight) * 100.0, 2) if total_weight > 0 else 0.0
        return RubricEvaluationResult(
            rubric_id=rubric.id,
            weighted_percentage=pct,
            knockout_triggered=bool(knockouts),
            knockout_criteria=tuple(knockouts),
        )
