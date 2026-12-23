"""Silver-medalist talent rediscovery and re-engagement scoring engine."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.models.ats import JobApplication
from smarthire_enterprise.models.candidate import CandidateProfile
from smarthire_enterprise.models.enums import ApplicationStage
from smarthire_enterprise.services.matching.scorer import (
    CandidateJobScorer,
    JobRequirementSpec,
)


@dataclass(frozen=True, slots=True)
class SilverMedalistMatch:
    """Past late-stage candidate matched to a newly opened role."""

    candidate_id: str
    previous_application_id: str
    previous_job_id: str
    highest_stage_reached: ApplicationStage
    new_job_match_score: float
    rediscovery_score: float
    rationale: str


class TalentRediscoveryService:
    """Identifies and ranks silver-medalist candidates from past pipelines."""

    LATE_STAGE_BONUSES: dict[ApplicationStage, float] = {
        ApplicationStage.OFFER_EXTENDED: 20.0,
        ApplicationStage.FINAL_REVIEW: 16.0,
        ApplicationStage.ONSITE_PANEL: 12.0,
        ApplicationStage.TECHNICAL_INTERVIEW: 8.0,
    }

    def __init__(self, scorer: CandidateJobScorer | None = None) -> None:
        self._scorer = scorer or CandidateJobScorer()

    @staticmethod
    def _highest_late_stage(app: JobApplication) -> ApplicationStage | None:
        reached = {entry.to_stage for entry in app.stage_history}
        for stage in (
            ApplicationStage.OFFER_EXTENDED,
            ApplicationStage.FINAL_REVIEW,
            ApplicationStage.ONSITE_PANEL,
            ApplicationStage.TECHNICAL_INTERVIEW,
        ):
            if stage in reached:
                return stage
        return None

    def find_silver_medalists(
        self,
        new_job: JobRequirementSpec,
        past_applications: list[JobApplication],
        candidates: dict[str, CandidateProfile],
        *,
        min_match_score: float = 55.0,
        top_k: int = 10,
    ) -> list[SilverMedalistMatch]:
        """Rank past non-hired late-stage candidates for a new job opening."""
        best_by_candidate: dict[str, SilverMedalistMatch] = {}

        for app in past_applications:
            if app.job_id == new_job.job_id or app.stage == ApplicationStage.HIRED:
                continue
            if app.knockout_failed:
                continue
            cand = candidates.get(app.candidate_id)
            if not cand or cand.is_deleted:
                continue

            late_stage = self._highest_late_stage(app)
            if late_stage is None:
                continue

            compat = self._scorer.score(cand, new_job)
            if compat.overall_score < min_match_score:
                continue

            bonus = self.LATE_STAGE_BONUSES.get(late_stage, 0.0)
            rediscovery = round(min(100.0, compat.overall_score + bonus * 0.5), 2)
            match = SilverMedalistMatch(
                candidate_id=cand.id,
                previous_application_id=app.id,
                previous_job_id=app.job_id,
                highest_stage_reached=late_stage,
                new_job_match_score=compat.overall_score,
                rediscovery_score=rediscovery,
                rationale=f"Reached {late_stage.value} on job {app.job_id}; {compat.overall_score:.1f}% match.",
            )
            prev = best_by_candidate.get(cand.id)
            if prev is None or match.rediscovery_score > prev.rediscovery_score:
                best_by_candidate[cand.id] = match

        ranked = sorted(best_by_candidate.values(), key=lambda m: m.rediscovery_score, reverse=True)
        return ranked[:top_k]
