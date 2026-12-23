"""Executive analytics and CSV report export REST endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Response

from smarthire_enterprise.api.dependencies import get_app_state, require_roles
from smarthire_enterprise.api.state import AppState
from smarthire_enterprise.models.enums import UserRole
from smarthire_enterprise.services.security.rbac import AccessPrincipal

router = APIRouter(prefix="/api/v2/analytics", tags=["Analytics"])


@router.get("/executive")
def executive_summary(
    period_label: str = "current",
    _principal: AccessPrincipal = Depends(require_roles(UserRole.RECRUITER, UserRole.HIRING_MANAGER, UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Return unified executive recruitment KPIs."""
    snap = state.analytics.build_snapshot(
        period_label=period_label,
        jobs=list(state.jobs.values()),
        applications=list(state.applications.values()),
        offers=list(state.offers.values()),
    )
    return {
        "period_label": snap.period_label,
        "total_applications": snap.funnel.total_applications,
        "hired_count": snap.funnel.hired_count,
        "overall_hire_rate_pct": snap.funnel.overall_hire_rate_pct,
        "time_to_hire_days_mean": snap.velocity.time_to_hire_days_mean,
    }


@router.get("/funnel.csv")
def export_funnel_csv(
    _principal: AccessPrincipal = Depends(require_roles(UserRole.RECRUITER, UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> Response:
    """Export hiring funnel metrics as downloadable CSV."""
    snap = state.analytics.build_snapshot(
        period_label="current",
        jobs=list(state.jobs.values()),
        applications=list(state.applications.values()),
    )
    csv_text = state.report_builder.funnel_to_csv(snap.funnel)
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="hiring-funnel.csv"'},
    )
