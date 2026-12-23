"""Candidate profile, completeness, and resume intelligence endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr, Field

from smarthire_enterprise.api.dependencies import get_app_state, get_current_principal
from smarthire_enterprise.api.state import AppState
from smarthire_enterprise.core.exceptions import NotFoundError
from smarthire_enterprise.models.candidate import CandidateProfile, CandidateSkill
from smarthire_enterprise.models.enums import AvailabilityStatus
from smarthire_enterprise.services.security.rbac import AccessPrincipal, ResourceContext

router = APIRouter(prefix="/api/v2/candidates", tags=["Candidates"])


class CandidateCreateRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    headline: str = ""
    bio: str = ""
    location: str = ""
    experience_years: float = Field(default=0.0, ge=0.0)
    expected_salary: int | None = None
    availability: AvailabilityStatus = AvailabilityStatus.ONE_MONTH
    skills: list[str] = Field(default_factory=list)


class ResumeAnalyzeRequest(BaseModel):
    raw_text: str = Field(min_length=10)


@router.post("", status_code=201)
def create_candidate(
    payload: CandidateCreateRequest,
    principal: AccessPrincipal = Depends(get_current_principal),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Create or update a candidate profile with skill taxonomy normalization."""
    skills = [
        CandidateSkill(
            name=state.taxonomy.display_name(s),
            canonical_name=state.taxonomy.normalize(s),
            category=state.taxonomy.categorize(s),
        )
        for s in payload.skills
    ]
    profile = CandidateProfile(
        user_id=principal.user_id,
        full_name=payload.full_name,
        email=payload.email,
        headline=payload.headline,
        bio=payload.bio,
        location=payload.location,
        experience_years=payload.experience_years,
        expected_salary=payload.expected_salary,
        availability=payload.availability,
        skills=skills,
        tenant_id=principal.tenant_id,
    )
    state.candidates[profile.id] = profile
    return profile.model_dump(mode="json")


@router.get("/{candidate_id}/completeness")
def get_completeness(
    candidate_id: str,
    principal: AccessPrincipal = Depends(get_current_principal),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Return weighted profile completeness score and improvement tips."""
    profile = state.candidates.get(candidate_id)
    if not profile:
        raise NotFoundError(f"CandidateProfile {candidate_id} not found")
    state.rbac.authorize(
        principal,
        "read",
        ResourceContext("candidate_profile", owner_id=profile.user_id, tenant_id=profile.tenant_id),
    )
    rep = state.candidate_workflow.compute_completeness(profile)
    return {
        "score": rep.score,
        "is_submission_ready": rep.is_submission_ready,
        "completed_sections": rep.completed_sections,
        "missing_sections": rep.missing_sections,
        "recommendations": rep.recommendations,
    }


@router.post("/analyze-resume")
def analyze_resume_text(
    payload: ResumeAnalyzeRequest,
    _principal: AccessPrincipal = Depends(get_current_principal),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Extract entities and compute ATS quality score from raw resume text."""
    entities = state.resume_quality._entities.extract(payload.raw_text)
    quality = state.resume_quality.analyze(payload.raw_text)
    return {
        "entities": {
            "emails": entities.emails,
            "phones": entities.phones,
            "skills": entities.skills,
            "degrees": entities.degrees,
            "estimated_years_experience": entities.estimated_years_experience,
        },
        "quality": {
            "overall_score": quality.overall_score,
            "section_score": quality.section_score,
            "impact_score": quality.impact_score,
            "ats_readiness_score": quality.ats_readiness_score,
            "suggestions": quality.suggestions,
        },
    }
