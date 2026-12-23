"""Pre-application screening questionnaires, knockout evaluation, and weighted scoring."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.models.ats import JobApplication, ScreeningAnswer, ScreeningQuestion


@dataclass(frozen=True, slots=True)
class ScreeningEvaluationResult:
    """Result of evaluating candidate answers against screening questions."""

    score_percentage: float
    knockout_failed: bool
    failed_knockout_ids: tuple[str, ...]
    passed_question_ids: tuple[str, ...]


class ScreeningQuestionnaireService:
    """Evaluates boolean, choice, numeric, and text screening questions."""

    @staticmethod
    def _matches_expected(question: ScreeningQuestion, answer_value: str) -> bool:
        expected = question.expected_answer.strip().lower()
        actual = answer_value.strip().lower()
        if not expected:
            return bool(actual)
        if question.question_type == "numeric":
            try:
                return float(actual) >= float(expected)
            except ValueError:
                return False
        return actual == expected

    def evaluate(
        self,
        questions: list[ScreeningQuestion],
        answers: list[ScreeningAnswer],
    ) -> ScreeningEvaluationResult:
        """Score answers and flag any failed knockout questions."""
        if not questions:
            return ScreeningEvaluationResult(
                score_percentage=100.0,
                knockout_failed=False,
                failed_knockout_ids=(),
                passed_question_ids=(),
            )

        ans_map = {a.question_id: a.answer_value for a in answers}
        total_weight = 0.0
        earned_weight = 0.0
        failed_ko: list[str] = []
        passed: list[str] = []

        for q in questions:
            total_weight += q.weight
            ans = ans_map.get(q.id, "")
            ok = self._matches_expected(q, ans)
            if ok:
                earned_weight += q.weight
                passed.append(q.id)
            elif q.is_knockout:
                failed_ko.append(q.id)

        pct = round((earned_weight / total_weight) * 100.0, 2) if total_weight > 0 else 100.0
        return ScreeningEvaluationResult(
            score_percentage=pct,
            knockout_failed=bool(failed_ko),
            failed_knockout_ids=tuple(failed_ko),
            passed_question_ids=tuple(passed),
        )

    def apply_to_application(
        self,
        application: JobApplication,
        questions: list[ScreeningQuestion],
        answers: list[ScreeningAnswer],
    ) -> ScreeningEvaluationResult:
        """Evaluate answers and persist score + knockout flag onto JobApplication."""
        res = self.evaluate(questions, answers)
        application.screening_score = res.score_percentage
        application.knockout_failed = res.knockout_failed
        application.touch()
        return res
