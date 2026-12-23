"""Unit tests for MatchExplainerService."""

from __future__ import annotations

from smarthire_enterprise.models.candidate import CandidateProfile, CandidateSkill
from smarthire_enterprise.services.matching.explainer import MatchExplainerService
from smarthire_enterprise.services.matching.scorer import CandidateJobScorer, JobRequirementSpec


def test_match_explanation_and_skill_gaps() -> None:
    scorer = CandidateJobScorer()
    explainer = MatchExplainerService()
    job = JobRequirementSpec(
        job_id="j1",
        title="Backend Engineer",
        description="Python and Kubernetes role",
        required_skills=("Python", "Kubernetes"),
        min_experience_years=3.0,
        is_remote=True,
    )
    cand = CandidateProfile(
        user_id="u1",
        full_name="Alex",
        email="alex@dev.io",
        experience_years=4.0,
        open_to_remote=True,
        skills=[CandidateSkill(name="Python"), CandidateSkill(name="Docker")],
    )
    score = scorer.score(cand, job)
    exp = explainer.explain(score, job)

    assert exp.match_tier in {"EXCELLENT_FIT", "STRONG_FIT"}
    assert len(exp.strengths) >= 2
    assert len(exp.skill_gaps) == 1
    assert exp.skill_gaps[0].skill_name == "Kubernetes"
    assert exp.skill_gaps[0].closest_candidate_skill == "Docker"
    assert exp.skill_gaps[0].gap_severity == "MODERATE"
