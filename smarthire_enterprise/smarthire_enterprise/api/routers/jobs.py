"""Job posting, JD analysis, full-text search, and candidate matching endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field

from smarthire_enterprise.api.dependencies import get_app_state, get_current_principal, require_roles
from smarthire_enterprise.api.state import AppState
from smarthire_enterprise.core.exceptions import NotFoundError
from smarthire_enterprise.models.enums import EmploymentType, UserRole
from smarthire_enterprise.models.job import JobPosting, JobSkillRequirement
from smarthire_enterprise.services.matching.scorer import JobRequirementSpec
from smarthire_enterprise.services.security.rbac import AccessPrincipal

router = APIRouter(prefix="/api/v2/jobs", tags=["Jobs & Matching"])


class JobCreateRequest(BaseModel):
    company_id: str = "cmp_default"
    department: str = "Engineering"
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(min_length=20)
    location: str = "Remote"
    is_remote: bool = True
    employment_type: EmploymentType = EmploymentType.FULL_TIME
    salary_min: int | None = None
    salary_max: int | None = None
    experience_min: float = 0.0
    required_skills: list[str] = Field(default_factory=list)


class JDAnalyzeRequest(BaseModel):
    title: str
    description: str
    requirements: str = ""


@router.post("", status_code=201)
def create_job(
    payload: JobCreateRequest,
    principal: AccessPrincipal = Depends(require_roles(UserRole.RECRUITER, UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Create a draft job posting and index it for search."""
    skills = [JobSkillRequirement(skill_name=s, is_required=True) for s in payload.required_skills]
    job = JobPosting(
        company_id=payload.company_id,
        recruiter_id=principal.user_id,
        department=payload.department,
        title=payload.title,
        description=payload.description,
        location=payload.location,
        is_remote=payload.is_remote,
        employment_type=payload.employment_type,
        salary_min=payload.salary_min,
        salary_max=payload.salary_max,
        experience_min=payload.experience_min,
        skills=skills,
        tenant_id=principal.tenant_id,
    )
    state.jobs[job.id] = job
    state.search_index.index_document(
        job.id,
        {
            "title": (job.title, 3.0),
            "skills": (" ".join(payload.required_skills), 2.0),
            "description": (job.description, 1.0),
        },
    )
    return job.model_dump(mode="json")


@router.post("/{job_id}/publish")
def publish_job(
    job_id: str,
    _principal: AccessPrincipal = Depends(require_roles(UserRole.RECRUITER, UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Publish a draft job posting."""
    job = state.jobs.get(job_id)
    if not job:
        raise NotFoundError(f"JobPosting {job_id} not found")
    state.job_lifecycle.publish(job)
    return job.model_dump(mode="json")


@router.get("/search")
def search_jobs(
    q: str = Query(default="", min_length=0),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Full-text weighted search over indexed jobs."""
    if not q.strip():
        return {"items": [j.model_dump(mode="json") for j in state.jobs.values()]}
    hits = state.search_index.search(q)
    items = []
    for h in hits:
        job = state.jobs.get(h.doc_id)
        if job:
            items.append({"score": h.score, "matched_terms": h.matched_terms, "job": job.model_dump(mode="json")})
    return {"items": items}


@router.post("/analyze-jd")
def analyze_jd(
    payload: JDAnalyzeRequest,
    _principal: AccessPrincipal = Depends(get_current_principal),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Analyze a job description for inclusivity bias, readability, and skills."""
    res = state.jd_analyzer.analyze(payload.title, payload.description, payload.requirements)
    return {
        "readability_score": res.readability_score,
        "inclusivity_score": res.inclusivity_score,
        "extracted_skills": res.extracted_skills,
        "bias_findings": [
            {"phrase": b.phrase, "category": b.category, "suggestion": b.suggestion}
            for b in res.bias_findings
        ],
        "suggestions": res.suggestions,
    }


@router.get("/{job_id}/matches")
def match_candidates(
    job_id: str,
    top_k: int = Query(default=10, ge=1, le=50),
    _principal: AccessPrincipal = Depends(require_roles(UserRole.RECRUITER, UserRole.HIRING_MANAGER, UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Recommend and explain top matching candidates for a job."""
    job = state.jobs.get(job_id)
    if not job:
        raise NotFoundError(f"JobPosting {job_id} not found")
    spec = JobRequirementSpec(
        job_id=job.id,
        title=job.title,
        description=job.description,
        required_skills=tuple(s.skill_name for s in job.skills if s.is_required),
        preferred_skills=tuple(s.skill_name for s in job.skills if not s.is_required),
        min_experience_years=job.experience_min,
        location=job.location,
        is_remote=job.is_remote,
        salary_min=job.salary_min,
        salary_max=job.salary_max,
    )
    recs = state.recommender.recommend_candidates_for_job(spec, list(state.candidates.values()), top_k=top_k)
    return {
        "job_id": job.id,
        "matches": [
            {
                "rank": r.rank,
                "candidate_id": r.score.candidate_id,
                "overall_score": r.score.overall_score,
                "tier": r.explanation.match_tier,
                "headline": r.explanation.summary_headline,
                "strengths": r.explanation.strengths,
            }
            for r in recs
        ],
    }
