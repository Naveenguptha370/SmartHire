"""ATS application submission, stage transition, and SLA monitoring REST endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from smarthire_enterprise.api.dependencies import get_app_state, get_current_principal, require_roles
from smarthire_enterprise.api.state import AppState
from smarthire_enterprise.models.enums import ApplicationStage, UserRole
from smarthire_enterprise.services.security.rbac import AccessPrincipal

router = APIRouter(prefix="/api/v2/ats", tags=["ATS"])


class SubmitApplicationRequest(BaseModel):
    job_id: str
    candidate_id: str
    match_score: float = 0.0
    cover_letter: str = ""
    source: str = "direct"


class StageTransitionRequest(BaseModel):
    target_stage: ApplicationStage
    reason: str = ""


@router.post("/applications", status_code=201)
def submit_application(
    payload: SubmitApplicationRequest,
    principal: AccessPrincipal = Depends(get_current_principal),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Submit a job application through the ATS pipeline engine."""
    app = state.ats_pipeline.submit_application(
        job_id=payload.job_id,
        candidate_id=payload.candidate_id,
        match_score=payload.match_score,
        cover_letter=payload.cover_letter,
        source=payload.source,
        tenant_id=principal.tenant_id,
    )
    state.applications[app.id] = app
    return app.model_dump(mode="json")


@router.post("/applications/{application_id}/stage")
def transition_application_stage(
    application_id: str,
    payload: StageTransitionRequest,
    principal: AccessPrincipal = Depends(require_roles(UserRole.RECRUITER, UserRole.HIRING_MANAGER, UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Transition an application to a new pipeline stage."""
    updated = state.ats_pipeline.transition_stage(
        application_id,
        payload.target_stage,
        actor_id=principal.user_id,
        reason=payload.reason,
    )
    return updated.model_dump(mode="json")


@router.get("/sla-breaches")
def list_sla_breaches(
    _principal: AccessPrincipal = Depends(require_roles(UserRole.RECRUITER, UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Return active SLA breaches across ATS applications."""
    alerts = state.sla_monitor.scan_breaches(list(state.applications.values()))
    return {
        "count": len(alerts),
        "alerts": [
            {
                "application_id": a.application_id,
                "stage": a.stage.value,
                "overdue_hours": a.overdue_hours,
                "severity": a.severity,
            }
            for a in alerts
        ],
    }
