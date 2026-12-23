"""Authentication REST endpoints: register, login, refresh rotation, and profile."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr, Field

from smarthire_enterprise.api.dependencies import get_app_state, get_current_principal
from smarthire_enterprise.api.state import AppState
from smarthire_enterprise.core.exceptions import AuthenticationError, ConflictError
from smarthire_enterprise.models.enums import AuditAction, UserRole
from smarthire_enterprise.models.user import UserAccount
from smarthire_enterprise.services.security.rbac import AccessPrincipal

router = APIRouter(prefix="/api/v2/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=8)
    role: UserRole = UserRole.CANDIDATE
    tenant_id: str = "default"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


@router.post("/register", status_code=201)
def register(payload: RegisterRequest, state: AppState = Depends(get_app_state)) -> dict:
    """Register a new user account and issue initial JWT pair."""
    email_low = payload.email.lower()
    if any(u.email.lower() == email_low for u in state.users.values()):
        raise ConflictError("An account with this email already exists")

    pw_hash = state.passwords.hash_password(payload.password, email=email_low)
    user = UserAccount(
        email=email_low,
        full_name=payload.full_name,
        password_hash=pw_hash,
        role=payload.role,
        tenant_id=payload.tenant_id,
    )
    state.users[user.id] = user
    tokens = state.tokens.issue_token_pair(
        user_id=user.id,
        role=user.role.value,
        tenant_id=user.tenant_id,
    )
    state.admin.audit.record(
        actor_id=user.id,
        action=AuditAction.CREATE,
        entity_type="user",
        entity_id=user.id,
        tenant_id=user.tenant_id,
    )
    return {
        "user": user.model_dump(mode="json", exclude={"password_hash"}),
        "access_token": tokens.access_token,
        "refresh_token": tokens.refresh_token,
        "token_type": tokens.token_type,
    }


@router.post("/login")
def login(payload: LoginRequest, state: AppState = Depends(get_app_state)) -> dict:
    """Authenticate credentials and issue access + refresh JWT pair."""
    email_low = payload.email.lower()
    user = next((u for u in state.users.values() if u.email.lower() == email_low), None)
    if user is None:
        raise AuthenticationError("Invalid email or password")
    if user.is_suspended or not user.is_active:
        raise AuthenticationError("Account is suspended or inactive")
    ok = state.passwords.authenticate_with_lockout(email_low, payload.password, user.password_hash)
    if not ok:
        raise AuthenticationError("Invalid email or password")

    user.record_login()
    tokens = state.tokens.issue_token_pair(
        user_id=user.id,
        role=user.role.value,
        tenant_id=user.tenant_id,
    )
    return {
        "access_token": tokens.access_token,
        "refresh_token": tokens.refresh_token,
        "token_type": tokens.token_type,
        "expires_in_seconds": tokens.expires_in_seconds,
    }


@router.post("/refresh")
def refresh(payload: RefreshRequest, state: AppState = Depends(get_app_state)) -> dict:
    """Rotate refresh token and issue a fresh token pair."""
    tokens = state.tokens.rotate_refresh_token(payload.refresh_token)
    return {
        "access_token": tokens.access_token,
        "refresh_token": tokens.refresh_token,
        "token_type": tokens.token_type,
    }


@router.get("/me")
def me(
    principal: AccessPrincipal = Depends(get_current_principal),
    state: AppState = Depends(get_app_state),
) -> dict:
    """Return authenticated user profile."""
    user = state.users.get(principal.user_id)
    if not user:
        raise AuthenticationError("User no longer exists")
    return user.model_dump(mode="json", exclude={"password_hash"})
