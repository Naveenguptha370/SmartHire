"""Unit tests for TokenService."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import AuthenticationError
from smarthire_enterprise.services.security.tokens import TokenService


def test_jwt_issue_verify_rotate_and_revoke() -> None:
    svc = TokenService(secret_key="super-secret-test-key-at-least-32-bytes")
    pair = svc.issue_token_pair(user_id="usr_1", role="RECRUITER", tenant_id="acme")

    claims = svc.verify_token(pair.access_token, expected_type="access")
    assert claims.user_id == "usr_1"
    assert claims.role == "RECRUITER"
    assert claims.tenant_id == "acme"

    with pytest.raises(AuthenticationError, match="Expected refresh token"):
        svc.verify_token(pair.access_token, expected_type="refresh")

    new_pair = svc.rotate_refresh_token(pair.refresh_token)
    assert new_pair.access_token != pair.access_token

    with pytest.raises(AuthenticationError, match="revoked"):
        svc.rotate_refresh_token(pair.refresh_token)

    svc.revoke_token(new_pair.access_token)
    with pytest.raises(AuthenticationError, match="revoked"):
        svc.verify_token(new_pair.access_token)
