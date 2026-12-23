"""Enterprise admin console, user moderation, audit logs, and tenant management endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from smarthire_enterprise.api.dependencies import get_app_state, require_roles
from smarthire_enterprise.api.state import AppState
from smarthire_enterprise.core.exceptions import NotFoundError
from smarthire_enterprise.models.enums import TenantPlan, UserRole
from smarthire_enterprise.services.security.rbac import AccessPrincipal

router = APIRouter(prefix="/api/v2/admin", tags=["Admin & Enterprise"])


class CreateTenantRequest(BaseModel):
    name: str
    slug: str
    plan: TenantPlan = TenantPlan.STARTER
    primary_domain: str = ""


class SuspendUserRequest(BaseModel):
    reason: str = "Policy violation"


@router.get("/overview")
def admin_overview(
    _principal: AccessPrincipal = Depends(require_roles(UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Return platform-wide admin overview, audit chain status, and diagnostics."""
    snap = state.admin.build_overview(list(state.users.values()), list(state.jobs.values()))
    return {
        "total_users": snap.total_users,
        "active_users": snap.active_users,
        "suspended_users": snap.suspended_users,
        "flagged_jobs": snap.flagged_jobs,
        "audit_chain_valid": snap.audit_chain_valid,
        "audit_entries_count": snap.audit_entries_count,
        "diagnostics_status": snap.diagnostics.overall_status,
    }


@router.post("/users/{user_id}/suspend")
def suspend_user(
    user_id: str,
    payload: SuspendUserRequest,
    principal: AccessPrincipal = Depends(require_roles(UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Suspend a user account and record a tamper-evident audit entry."""
    user = state.users.get(user_id)
    if not user:
        raise NotFoundError(f"UserAccount {user_id} not found")
    state.admin.suspend_user(user, admin_id=principal.user_id, reason=payload.reason)
    return {"id": user.id, "is_active": user.is_active, "is_suspended": user.is_suspended}


@router.get("/audit-logs")
def list_audit_logs(
    entity_type: str | None = Query(default=None),
    _principal: AccessPrincipal = Depends(require_roles(UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Query tamper-evident audit logs with optional entity_type filter."""
    entries = state.admin.audit.query(entity_type=entity_type)
    chain_ok, bad_seq = state.admin.audit.verify_integrity()
    return {
        "chain_valid": chain_ok,
        "first_corrupt_sequence": bad_seq,
        "entries": [
            {
                "id": e.id,
                "sequence": e.sequence,
                "actor_id": e.actor_id,
                "action": e.action.value,
                "entity_type": e.entity_type,
                "entity_id": e.entity_id,
                "entry_hash": e.entry_hash,
            }
            for e in entries
        ],
    }


@router.post("/tenants", status_code=201)
def create_tenant(
    payload: CreateTenantRequest,
    _principal: AccessPrincipal = Depends(require_roles(UserRole.ADMIN)),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Provision a new isolated enterprise tenant workspace."""
    tenant = state.admin.tenants.create_tenant(
        payload.name,
        payload.slug,
        plan=payload.plan,
        primary_domain=payload.primary_domain,
    )
    return {
        "id": tenant.id,
        "name": tenant.name,
        "slug": tenant.slug,
        "plan": tenant.plan.value,
        "domain_verification_token": tenant.domain_verification_token,
    }
