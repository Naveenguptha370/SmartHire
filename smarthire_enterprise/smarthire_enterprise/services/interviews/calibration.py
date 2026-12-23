"""Interviewer calibration, leniency/severity bias detection, and inter-rater agreement."""

from __future__ import annotations

import statistics
from dataclasses import dataclass

from smarthire_enterprise.models.interview import InterviewScorecard


@dataclass(frozen=True, slots=True)
class InterviewerCalibrationReport:
    """Calibration metrics for an individual interviewer relative to cohort."""

    interviewer_id: str
    total_evaluations: int
    mean_criterion_score: float
    cohort_mean_score: float
    deviation: float
    hire_rate: float
    bias_tendency: str


class InterviewCalibrationService:
    """Detects interviewer scoring drift and computes inter-rater agreement."""

    POSITIVE_RECS: frozenset[str] = frozenset({"STRONG_HIRE", "HIRE"})

    def analyze_cohort(
        self,
        scorecards: list[InterviewScorecard],
        *,
        deviation_threshold: float = 0.65,
    ) -> list[InterviewerCalibrationReport]:
        """Compare each interviewer's average criterion score against the cohort mean."""
        submitted = [c for c in scorecards if c.submitted and c.scores]
        if not submitted:
            return []

        all_scores: list[float] = []
        by_iv: dict[str, list[InterviewScorecard]] = {}
        for card in submitted:
            by_iv.setdefault(card.interviewer_id, []).append(card)
            all_scores.extend(s.score for s in card.scores)

        cohort_mean = statistics.mean(all_scores) if all_scores else 0.0
        reports: list[InterviewerCalibrationReport] = []

        for iv_id, cards in sorted(by_iv.items()):
            iv_scores = [s.score for c in cards for s in c.scores]
            iv_mean = statistics.mean(iv_scores)
            dev = round(iv_mean - cohort_mean, 3)
            hire_rate = round(
                sum(1 for c in cards if c.recommendation in self.POSITIVE_RECS) / len(cards),
                3,
            )
            if dev >= deviation_threshold:
                tendency = "LENIENT"
            elif dev <= -deviation_threshold:
                tendency = "STRICT"
            else:
                tendency = "CALIBRATED"

            reports.append(
                InterviewerCalibrationReport(
                    interviewer_id=iv_id,
                    total_evaluations=len(cards),
                    mean_criterion_score=round(iv_mean, 3),
                    cohort_mean_score=round(cohort_mean, 3),
                    deviation=dev,
                    hire_rate=hire_rate,
                    bias_tendency=tendency,
                )
            )
        return reports

    def compute_inter_rater_agreement(self, scorecards: list[InterviewScorecard]) -> float:
        """Compute fraction of multi-interviewer applications with unanimous hire/no-hire direction."""
        by_app: dict[str, list[bool]] = {}
        for card in scorecards:
            if not card.submitted:
                continue
            is_hire = card.recommendation in self.POSITIVE_RECS
            by_app.setdefault(card.application_id, []).append(is_hire)

        multi = [vals for vals in by_app.values() if len(vals) >= 2]
        if not multi:
            return 1.0
        agreed = sum(1 for vals in multi if len(set(vals)) == 1)
        return round(agreed / len(multi), 3)
