"""FastAPI dependency injection helpers for state, JWT auth, and RBAC."""

from __future__ import annotations

from fastapi import Depends, Header, Request

from smarthire_enterprise.api.state import AppState
from smarthire_enterprise.core.exceptions import AuthenticationError, AuthorizationError
from smarthire_enterprise.models.enums import UserRole
from smarthire_enterprise.services.security.rbac import AccessPrincipal


def get_app_state(request: Request) -> AppState:
    """Retrieve the shared AppState attached to the FastAPI application."""
    return request.app.state.container


def get_current_principal(
    authorization: str | None = Header(default=None),
    state: AppState = Depends(get_app_state),
) -> AccessPrincipal:
    """Extract and verify Bearer JWT token into an AccessPrincipal."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise AuthenticationError("Missing or malformed Authorization header")
    token = authorization.split(" ", 1)[1].strip()
    claims = state.tokens.verify_token(token, expected_type="access")
    return AccessPrincipal(
        user_id=claims.user_id,
        role=UserRole(claims.role),
        tenant_id=claims.tenant_id,
    )


def require_roles(*allowed_roles: UserRole):
    """Dependency factory enforcing that the authenticated user holds one of `allowed_roles`."""

    def _checker(principal: AccessPrincipal = Depends(get_current_principal)) -> AccessPrincipal:
        if principal.role not in allowed_roles and principal.role != UserRole.SUPER_ADMIN:
            raise AuthorizationError(
                f"Requires one of roles: {[r.value for r in allowed_roles]}"
            )
        return principal

    return _checker
