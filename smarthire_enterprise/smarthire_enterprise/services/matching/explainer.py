"""Explainable AI match breakdown, skill gap analysis, and upskilling recommendations."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.services.candidate.skill_taxonomy import SkillTaxonomyService
from smarthire_enterprise.services.matching.scorer import CompatibilityScore, JobRequirementSpec


@dataclass(frozen=True, slots=True)
class SkillGapItem:
    """Represents a missing skill and the closest transferable skill if any."""

    skill_name: str
    is_required: bool
    closest_candidate_skill: str | None
    gap_severity: str
    learning_recommendation: str


@dataclass(frozen=True, slots=True)
class MatchExplanation:
    """Human-readable explanation of a candidate-job CompatibilityScore."""

    candidate_id: str
    job_id: str
    match_tier: str
    summary_headline: str
    strengths: tuple[str, ...]
    skill_gaps: tuple[SkillGapItem, ...]
    recruiter_talking_points: tuple[str, ...]


class MatchExplainerService:
    """Transforms numeric CompatibilityScore objects into actionable explanations."""

    def __init__(self, taxonomy: SkillTaxonomyService | None = None) -> None:
        self._taxonomy = taxonomy or SkillTaxonomyService()

    @staticmethod
    def classify_tier(overall_score: float) -> str:
        """Map 0-100 score to a recruiting priority tier."""
        if overall_score >= 85.0:
            return "EXCELLENT_FIT"
        if overall_score >= 70.0:
            return "STRONG_FIT"
        if overall_score >= 50.0:
            return "POTENTIAL_FIT"
        return "LOW_FIT"

    def explain(
        self,
        score: CompatibilityScore,
        job: JobRequirementSpec,
    ) -> MatchExplanation:
        """Generate structured strengths, skill gaps, and talking points."""
        tier = self.classify_tier(score.overall_score)
        strengths: list[str] = []
        talking_points: list[str] = []

        if score.matched_required_skills:
            disp = [self._taxonomy.display_name(s) for s in score.matched_required_skills]
            strengths.append(f"Matches {len(disp)} required skills: {', '.join(disp)}.")
        if score.matched_preferred_skills:
            disp = [self._taxonomy.display_name(s) for s in score.matched_preferred_skills]
            strengths.append(f"Also brings preferred skills: {', '.join(disp)}.")
        if score.experience_score >= 95.0:
            strengths.append(f"Meets or exceeds the {job.min_experience_years:.0f}+ years experience requirement.")
        if score.location_score >= 95.0:
            strengths.append("Location/remote preferences align directly with role requirements.")
        if score.compensation_score >= 95.0:
            strengths.append("Compensation expectations fall within the approved budget band.")

        gaps: list[SkillGapItem] = []
        for missing in score.missing_required_skills:
            closest = score.partial_skill_matches.get(missing)
            disp_missing = self._taxonomy.display_name(missing)
            if closest:
                disp_closest = self._taxonomy.display_name(closest)
                gaps.append(
                    SkillGapItem(
                        skill_name=disp_missing,
                        is_required=True,
                        closest_candidate_skill=disp_closest,
                        gap_severity="MODERATE",
                        learning_recommendation=(
                            f"Leverage existing {disp_closest} background to ramp up on {disp_missing}."
                        ),
                    )
                )
                talking_points.append(
                    f"Assess how candidate's {disp_closest} experience transfers to {disp_missing}."
                )
            else:
                gaps.append(
                    SkillGapItem(
                        skill_name=disp_missing,
                        is_required=True,
                        closest_candidate_skill=None,
                        gap_severity="HIGH",
                        learning_recommendation=f"Build foundational hands-on project experience with {disp_missing}.",
                    )
                )
                talking_points.append(f"Probe candidate's willingness and timeline to learn {disp_missing}.")

        if score.experience_score < 70.0:
            talking_points.append("Explore depth of ownership to compensate for fewer total years of experience.")
        if not talking_points:
            talking_points.append("Fast-track to technical deep dive on system architecture and team fit.")

        headline = (
            f"{tier.replace('_', ' ').title()} ({score.overall_score:.1f}/100) for {job.title}"
        )

        return MatchExplanation(
            candidate_id=score.candidate_id,
            job_id=score.job_id,
            match_tier=tier,
            summary_headline=headline,
            strengths=tuple(strengths),
            skill_gaps=tuple(gaps),
            recruiter_talking_points=tuple(talking_points),
        )
