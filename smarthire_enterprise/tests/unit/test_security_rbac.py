"""Unit tests for RBACPolicyEngine."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import AuthorizationError
from smarthire_enterprise.models.enums import UserRole
from smarthire_enterprise.models.user import PermissionGrant
from smarthire_enterprise.services.security.rbac import (
    AccessPrincipal,
    RBACPolicyEngine,
    ResourceContext,
)


def test_rbac_ownership_tenant_isolation_and_grants() -> None:
    rbac = RBACPolicyEngine()
    cand = AccessPrincipal(user_id="c1", role=UserRole.CANDIDATE, tenant_id="t1")
    rec = AccessPrincipal(user_id="r1", role=UserRole.RECRUITER, tenant_id="t1")

    rbac.authorize(cand, "update", ResourceContext("candidate_profile", owner_id="c1", tenant_id="t1"))
    with pytest.raises(AuthorizationError):
        rbac.authorize(cand, "update", ResourceContext("candidate_profile", owner_id="c2", tenant_id="t1"))

    # Cross-tenant isolation
    with pytest.raises(AuthorizationError):
        rbac.authorize(rec, "update", ResourceContext("application", owner_id="c1", tenant_id="t2"))

    # Explicit grant
    rbac.add_grant(
        PermissionGrant(
            user_id="r1", resource="audit_log", action="read",
            scope="tenant", granted_by="admin_1", tenant_id="t1",
        )
    )
    assert rbac.is_allowed(rec, "read", ResourceContext("audit_log", tenant_id="t1")) is True
