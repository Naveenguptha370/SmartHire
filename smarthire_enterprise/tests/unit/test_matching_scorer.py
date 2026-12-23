"""Unit tests for CandidateJobScorer."""

from __future__ import annotations

from smarthire_enterprise.models.candidate import CandidateProfile, CandidateSkill
from smarthire_enterprise.services.matching.scorer import (
    CandidateJobScorer,
    JobRequirementSpec,
)


def test_multi_factor_compatibility_scoring() -> None:
    scorer = CandidateJobScorer()
    job = JobRequirementSpec(
        job_id="job_1",
        title="Senior Python Backend Engineer",
        description="Build FastAPI microservices with PostgreSQL and Kubernetes.",
        required_skills=("Python", "FastAPI", "PostgreSQL", "Kubernetes"),
        preferred_skills=("Docker", "Redis"),
        min_experience_years=5.0,
        location="Austin, TX",
        is_remote=True,
        salary_min=130000,
        salary_max=170000,
    )

    strong = CandidateProfile(
        user_id="u1",
        full_name="Alex Mercer",
        email="alex@dev.io",
        headline="Senior Python & FastAPI Engineer",
        bio="6 years building distributed PostgreSQL and Kubernetes microservices.",
        experience_years=6.0,
        expected_salary=160000,
        open_to_remote=True,
        skills=[
            CandidateSkill(name="py"),
            CandidateSkill(name="FastAPI"),
            CandidateSkill(name="postgres"),
            CandidateSkill(name="k8s"),
            CandidateSkill(name="Docker"),
        ],
    )
    weak = CandidateProfile(
        user_id="u2",
        full_name="Pat Designer",
        email="pat@design.io",
        headline="Graphic Designer",
        experience_years=1.0,
        expected_salary=220000,
        open_to_remote=False,
        location="Miami, FL",
        skills=[CandidateSkill(name="Figma")],
    )

    s_strong = scorer.score(strong, job)
    s_weak = scorer.score(weak, job)
    assert s_strong.overall_score > 80.0
    assert s_strong.skill_score >= 90.0
    assert s_strong.missing_required_skills == ()
    assert s_weak.overall_score < 35.0
    assert len(s_weak.missing_required_skills) == 4
