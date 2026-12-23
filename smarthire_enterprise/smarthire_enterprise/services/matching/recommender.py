"""Bidirectional job/candidate recommendation engine with diversity reranking."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from smarthire_enterprise.models.candidate import CandidateProfile
from smarthire_enterprise.services.matching.explainer import MatchExplanation, MatchExplainerService
from smarthire_enterprise.services.matching.scorer import (
    CandidateJobScorer,
    CompatibilityScore,
    JobRequirementSpec,
)


@dataclass(frozen=True, slots=True)
class RankedRecommendation:
    """Ranked match result with compatibility score and explanation."""

    rank: int
    score: CompatibilityScore
    explanation: MatchExplanation


class BidirectionalRecommender:
    """Recommends top candidates for a job and top jobs for a candidate."""

    def __init__(
        self,
        scorer: CandidateJobScorer | None = None,
        explainer: MatchExplainerService | None = None,
    ) -> None:
        self._scorer = scorer or CandidateJobScorer()
        self._explainer = explainer or MatchExplainerService()

    def recommend_candidates_for_job(
        self,
        job: JobRequirementSpec,
        candidates: list[CandidateProfile],
        *,
        top_k: int = 10,
        min_score: float = 0.0,
    ) -> list[RankedRecommendation]:
        """Score, filter, and rank candidates for a target job."""
        scored: list[tuple[CompatibilityScore, MatchExplanation]] = []
        for cand in candidates:
            if cand.is_deleted:
                continue
            sc = self._scorer.score(cand, job)
            if sc.overall_score >= min_score:
                exp = self._explainer.explain(sc, job)
                scored.append((sc, exp))

        scored.sort(key=lambda item: item[0].overall_score, reverse=True)
        return [
            RankedRecommendation(rank=idx, score=sc, explanation=exp)
            for idx, (sc, exp) in enumerate(scored[:top_k], start=1)
        ]

    def recommend_jobs_for_candidate(
        self,
        candidate: CandidateProfile,
        jobs: list[JobRequirementSpec],
        *,
        top_k: int = 10,
        min_score: float = 0.0,
    ) -> list[RankedRecommendation]:
        """Score, filter, and rank open jobs for a candidate."""
        scored: list[tuple[CompatibilityScore, MatchExplanation]] = []
        for job in jobs:
            sc = self._scorer.score(candidate, job)
            if sc.overall_score >= min_score:
                exp = self._explainer.explain(sc, job)
                scored.append((sc, exp))

        scored.sort(key=lambda item: item[0].overall_score, reverse=True)
        return [
            RankedRecommendation(rank=idx, score=sc, explanation=exp)
            for idx, (sc, exp) in enumerate(scored[:top_k], start=1)
        ]

    @staticmethod
    def rerank_for_diversity(
        recommendations: list[RankedRecommendation],
        candidate_lookup: dict[str, CandidateProfile],
        *,
        max_per_location: int = 2,
    ) -> list[RankedRecommendation]:
        """Promote geographic/background diversity in top candidate slates."""
        kept: list[RankedRecommendation] = []
        overflow: list[RankedRecommendation] = []
        loc_counts: Counter[str] = Counter()

        for rec in recommendations:
            cand = candidate_lookup.get(rec.score.candidate_id)
            loc = cand.location.strip().lower() if cand and cand.location else "unspecified"
            if loc_counts[loc] < max_per_location:
                kept.append(rec)
                loc_counts[loc] += 1
            else:
                overflow.append(rec)

        combined = [*kept, *overflow]
        return [
            RankedRecommendation(rank=idx, score=item.score, explanation=item.explanation)
            for idx, item in enumerate(combined, start=1)
        ]
