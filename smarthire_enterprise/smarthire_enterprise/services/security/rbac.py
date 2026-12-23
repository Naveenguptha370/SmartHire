"""RBAC and ABAC authorization engine with tenant isolation and ownership guards."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.core.exceptions import AuthorizationError
from smarthire_enterprise.models.enums import UserRole
from smarthire_enterprise.models.user import PermissionGrant


@dataclass(frozen=True, slots=True)
class AccessPrincipal:
    """Authenticated caller context for authorization checks."""

    user_id: str
    role: UserRole
    tenant_id: str = "default"


@dataclass(frozen=True, slots=True)
class ResourceContext:
    """Target resource attributes for ABAC ownership and tenant checks."""

    resource_type: str
    owner_id: str | None = None
    tenant_id: str = "default"


class RBACPolicyEngine:
    """Evaluates role permissions, tenant boundaries, ownership, and explicit grants."""

    # (role) -> {(resource, action): scope} where scope in {"own", "tenant", "all"}
    DEFAULT_PERMISSIONS: dict[UserRole, dict[tuple[str, str], str]] = {
        UserRole.CANDIDATE: {
            ("candidate_profile", "read"): "own",
            ("candidate_profile", "update"): "own",
            ("resume", "create"): "own",
            ("resume", "read"): "own",
            ("application", "create"): "own",
            ("application", "read"): "own",
            ("job", "read"): "all",
        },
        UserRole.INTERVIEWER: {
            ("interview", "read"): "tenant",
            ("scorecard", "create"): "own",
            ("scorecard", "read"): "tenant",
            ("candidate_profile", "read"): "tenant",
            ("job", "read"): "tenant",
        },
        UserRole.RECRUITER: {
            ("job", "create"): "tenant",
            ("job", "read"): "tenant",
            ("job", "update"): "tenant",
            ("candidate_profile", "read"): "tenant",
            ("application", "read"): "tenant",
            ("application", "update"): "tenant",
            ("interview", "create"): "tenant",
            ("interview", "read"): "tenant",
            ("offer", "create"): "tenant",
            ("analytics", "read"): "tenant",
        },
        UserRole.HIRING_MANAGER: {
            ("requisition", "create"): "tenant",
            ("requisition", "approve"): "tenant",
            ("job", "read"): "tenant",
            ("application", "read"): "tenant",
            ("application", "update"): "tenant",
            ("offer", "approve"): "tenant",
            ("analytics", "read"): "tenant",
        },
        UserRole.ADMIN: {
            ("user", "manage"): "tenant",
            ("job", "moderate"): "tenant",
            ("audit_log", "read"): "tenant",
            ("analytics", "read"): "tenant",
            ("tenant", "configure"): "tenant",
        },
        UserRole.SUPER_ADMIN: {
            ("*", "*"): "all",
        },
    }

    def __init__(self) -> None:
        self._grants: list[PermissionGrant] = []

    def add_grant(self, grant: PermissionGrant) -> PermissionGrant:
        """Register an explicit permission override grant."""
        self._grants.append(grant)
        return grant

    def is_allowed(
        self,
        principal: AccessPrincipal,
        action: str,
        resource: ResourceContext,
    ) -> bool:
        """Return True if principal is authorized to perform action on resource."""
        if principal.role == UserRole.SUPER_ADMIN:
            return True

        # Cross-tenant isolation for non-super-admin roles (except public job reads)
        if resource.tenant_id != principal.tenant_id and not (
            resource.resource_type == "job" and action == "read"
        ):
            return False

        role_perms = self.DEFAULT_PERMISSIONS.get(principal.role, {})
        scope = role_perms.get((resource.resource_type, action))

        if scope is None:
            for grant in self._grants:
                if (
                    grant.user_id == principal.user_id
                    and grant.tenant_id == principal.tenant_id
                    and grant.resource == resource.resource_type
                    and grant.action == action
                ):
                    scope = grant.scope
                    break

        if scope is None:
            return False
        if scope in {"all", "tenant"}:
            return True
        if scope == "own":
            return resource.owner_id is not None and resource.owner_id == principal.user_id
        return False

    def authorize(
        self,
        principal: AccessPrincipal,
        action: str,
        resource: ResourceContext,
    ) -> None:
        """Enforce authorization or raise AuthorizationError."""
        if not self.is_allowed(principal, action, resource):
            raise AuthorizationError(
                f"Role {principal.role.value} is not authorized to {action} {resource.resource_type}"
            )
