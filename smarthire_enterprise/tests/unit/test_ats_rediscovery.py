"""Unit tests for TalentRediscoveryService."""

from __future__ import annotations

from smarthire_enterprise.models.ats import JobApplication, StageHistoryEntry
from smarthire_enterprise.models.candidate import CandidateProfile, CandidateSkill
from smarthire_enterprise.models.enums import ApplicationStage
from smarthire_enterprise.services.ats.rediscovery import TalentRediscoveryService
from smarthire_enterprise.services.matching.scorer import JobRequirementSpec


def test_silver_medalist_rediscovery() -> None:
    svc = TalentRediscoveryService()
    c1 = CandidateProfile(
        user_id="u1",
        full_name="Alex Mercer",
        email="alex@dev.io",
        experience_years=5.0,
        open_to_remote=True,
        skills=[CandidateSkill(name="Python"), CandidateSkill(name="FastAPI"), CandidateSkill(name="PostgreSQL")],
    )
    past_app = JobApplication(
        job_id="old_job",
        candidate_id=c1.id,
        stage=ApplicationStage.REJECTED,
        stage_history=[
            StageHistoryEntry(from_stage=None, to_stage=ApplicationStage.APPLIED, actor_id=c1.id),
            StageHistoryEntry(from_stage=ApplicationStage.APPLIED, to_stage=ApplicationStage.FINAL_REVIEW, actor_id="rec_1"),
            StageHistoryEntry(from_stage=ApplicationStage.FINAL_REVIEW, to_stage=ApplicationStage.REJECTED, actor_id="rec_1"),
        ],
    )
    new_job = JobRequirementSpec(
        job_id="new_job",
        title="Backend Python Engineer",
        description="Build FastAPI and PostgreSQL microservices",
        required_skills=("Python", "FastAPI", "PostgreSQL"),
        min_experience_years=3.0,
        is_remote=True,
    )

    matches = svc.find_silver_medalists(new_job, [past_app], {c1.id: c1})
    assert len(matches) == 1
    assert matches[0].highest_stage_reached == ApplicationStage.FINAL_REVIEW
    assert matches[0].rediscovery_score > matches[0].new_job_match_score
