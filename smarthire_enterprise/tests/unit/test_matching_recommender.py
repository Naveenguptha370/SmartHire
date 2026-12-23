"""Unit tests for BidirectionalRecommender."""

from __future__ import annotations

from smarthire_enterprise.models.candidate import CandidateProfile, CandidateSkill
from smarthire_enterprise.services.matching.recommender import BidirectionalRecommender
from smarthire_enterprise.services.matching.scorer import JobRequirementSpec


def test_bidirectional_recommendations_and_diversity() -> None:
    rec = BidirectionalRecommender()
    job1 = JobRequirementSpec(
        job_id="j1",
        title="Python Backend Engineer",
        description="FastAPI and PostgreSQL",
        required_skills=("Python", "FastAPI", "PostgreSQL"),
        min_experience_years=3.0,
        is_remote=True,
    )
    job2 = JobRequirementSpec(
        job_id="j2",
        title="Frontend React Engineer",
        description="React and TypeScript",
        required_skills=("React", "TypeScript"),
        min_experience_years=2.0,
    )

    c1 = CandidateProfile(
        user_id="u1",
        full_name="Alex",
        email="alex@dev.io",
        location="Austin, TX",
        experience_years=5.0,
        open_to_remote=True,
        skills=[CandidateSkill(name="Python"), CandidateSkill(name="FastAPI"), CandidateSkill(name="PostgreSQL")],
    )
    c2 = CandidateProfile(
        user_id="u2",
        full_name="Bob",
        email="bob@dev.io",
        location="Austin, TX",
        experience_years=4.0,
        open_to_remote=True,
        skills=[CandidateSkill(name="Python"), CandidateSkill(name="FastAPI")],
    )
    c3 = CandidateProfile(
        user_id="u3",
        full_name="Cara",
        email="cara@dev.io",
        location="Seattle, WA",
        experience_years=4.0,
        open_to_remote=True,
        skills=[CandidateSkill(name="React"), CandidateSkill(name="TypeScript")],
    )

    cand_recs = rec.recommend_candidates_for_job(job1, [c1, c2, c3], top_k=3)
    assert cand_recs[0].score.candidate_id == c1.id
    assert cand_recs[0].rank == 1

    reranked = rec.rerank_for_diversity(cand_recs, {c.id: c for c in (c1, c2, c3)}, max_per_location=1)
    assert reranked[1].score.candidate_id == c3.id

    job_recs = rec.recommend_jobs_for_candidate(c1, [job1, job2], top_k=2)
    assert job_recs[0].score.job_id == "j1"
