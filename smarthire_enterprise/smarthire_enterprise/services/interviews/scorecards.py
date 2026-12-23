"""Scorecard submission, blind-feedback isolation, and panel consensus aggregation."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.core.exceptions import AuthorizationError, ConflictError
from smarthire_enterprise.models.base import utc_now
from smarthire_enterprise.models.interview import InterviewScorecard


@dataclass(frozen=True, slots=True)
class PanelConsensus:
    """Aggregated hiring panel decision across submitted scorecards."""

    application_id: str
    total_scorecards: int
    consensus_decision: str
    recommendation_counts: dict[str, int]
    has_strong_no_hire_veto: bool


class ScorecardService:
    """Manages interview scorecards with blind-feedback enforcement."""

    RECOMMENDATION_POINTS: dict[str, int] = {
        "STRONG_HIRE": 4,
        "HIRE": 3,
        "NO_HIRE": 2,
        "STRONG_NO_HIRE": 1,
    }

    def __init__(self) -> None:
        self._scorecards: dict[str, InterviewScorecard] = {}

    def submit_scorecard(self, scorecard: InterviewScorecard) -> InterviewScorecard:
        """Submit an interviewer scorecard, preventing duplicate submissions."""
        for existing in self._scorecards.values():
            if (
                existing.interview_id == scorecard.interview_id
                and existing.interviewer_id == scorecard.interviewer_id
                and existing.submitted
            ):
                raise ConflictError(
                    f"Interviewer {scorecard.interviewer_id} already submitted a scorecard for {scorecard.interview_id}"
                )
        scorecard.submitted = True
        scorecard.submitted_at = utc_now()
        scorecard.touch()
        self._scorecards[scorecard.id] = scorecard
        return scorecard

    def list_peer_scorecards(
        self,
        application_id: str,
        viewer_interviewer_id: str,
        *,
        is_hiring_manager_or_recruiter: bool = False,
    ) -> list[InterviewScorecard]:
        """Return scorecards for an application, enforcing blind feedback until viewer submits."""
        app_cards = [c for c in self._scorecards.values() if c.application_id == application_id and c.submitted]
        if not is_hiring_manager_or_recruiter:
            viewer_submitted = any(c.interviewer_id == viewer_interviewer_id for c in app_cards)
            if not viewer_submitted:
                raise AuthorizationError(
                    "Blind feedback enabled: submit your scorecard before viewing peer evaluations"
                )
        return app_cards

    def compute_consensus(self, application_id: str) -> PanelConsensus:
        """Aggregate all submitted scorecards for an application into a consensus decision."""
        app_cards = [c for c in self._scorecards.values() if c.application_id == application_id and c.submitted]
        if not app_cards:
            return PanelConsensus(
                application_id=application_id,
                total_scorecards=0,
                consensus_decision="PENDING",
                recommendation_counts={},
                has_strong_no_hire_veto=False,
            )

        counts: dict[str, int] = {}
        total_pts = 0
        veto = False
        for card in app_cards:
            counts[card.recommendation] = counts.get(card.recommendation, 0) + 1
            total_pts += self.RECOMMENDATION_POINTS.get(card.recommendation, 2)
            if card.recommendation == "STRONG_NO_HIRE":
                veto = True

        avg = total_pts / len(app_cards)
        if veto:
            decision = "NO_HIRE_VETO"
        elif avg >= 3.5:
            decision = "STRONG_HIRE"
        elif avg >= 2.75:
            decision = "HIRE"
        elif avg >= 2.25:
            decision = "SPLIT_DECISION"
        else:
            decision = "NO_HIRE"

        return PanelConsensus(
            application_id=application_id,
            total_scorecards=len(app_cards),
            consensus_decision=decision,
            recommendation_counts=counts,
            has_strong_no_hire_veto=veto,
        )
