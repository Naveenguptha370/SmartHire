"""Interview scheduling, .ics export, and scorecard REST endpoints."""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, Field

from smarthire_enterprise.api.dependencies import get_app_state, get_current_principal, require_roles
from smarthire_enterprise.api.state import AppState
from smarthire_enterprise.models.enums import InterviewMode, UserRole
from smarthire_enterprise.models.interview import InterviewScorecard
from smarthire_enterprise.services.security.rbac import AccessPrincipal

router = APIRouter(prefix="/api/v2/interviews", tags=["Interviews"])


class ScheduleInterviewRequest(BaseModel):
    application_id: str
    job_id: str
    candidate_id: str
    interviewer_ids: list[str] = Field(min_length=1)
    start_utc: datetime
    end_utc: datetime
    mode: InterviewMode = InterviewMode.VIDEO
    title: str = "Technical Interview"
    meeting_link: str = ""


class SubmitScorecardRequest(BaseModel):
    application_id: str
    rubric_id: str = "rub_default"
    recommendation: str = "HIRE"
    strengths: str = ""
    concerns: str = ""


@router.post("", status_code=201)
def schedule_interview(
    payload: ScheduleInterviewRequest,
    principal: AccessPrincipal = Depends(require_roles(UserRole.RECRUITER, UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Schedule an interview with conflict detection."""
    session = state.scheduler.schedule_interview(
        application_id=payload.application_id,
        job_id=payload.job_id,
        candidate_id=payload.candidate_id,
        interviewer_ids=payload.interviewer_ids,
        start_utc=payload.start_utc,
        end_utc=payload.end_utc,
        mode=payload.mode,
        title=payload.title,
        meeting_link=payload.meeting_link,
        tenant_id=principal.tenant_id,
    )
    return session.model_dump(mode="json")


@router.get("/{session_id}/ics")
def export_ics(
    session_id: str,
    _principal: AccessPrincipal = Depends(get_current_principal),
    state: AppState = Depends(get_app_state),
) -> Response:
    """Export RFC 5545 .ics calendar invite for an interview."""
    session = state.scheduler.get_session(session_id)
    ics_text = state.ics_generator.generate_invite(session)
    return Response(
        content=ics_text,
        media_type="text/calendar",
        headers={"Content-Disposition": f'attachment; filename="{session.id}.ics"'},
    )


@router.post("/{session_id}/scorecards", status_code=201)
def submit_scorecard(
    session_id: str,
    payload: SubmitScorecardRequest,
    principal: AccessPrincipal = Depends(require_roles(UserRole.INTERVIEWER, UserRole.RECRUITER, UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Submit an interview scorecard."""
    card = InterviewScorecard(
        interview_id=session_id,
        application_id=payload.application_id,
        interviewer_id=principal.user_id,
        rubric_id=payload.rubric_id,
        recommendation=payload.recommendation,
        strengths=payload.strengths,
        concerns=payload.concerns,
        tenant_id=principal.tenant_id,
    )
    saved = state.scorecards.submit_scorecard(card)
    return saved.model_dump(mode="json")
