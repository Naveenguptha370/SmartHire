"""Unit tests for APIKeyService."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import AuthenticationError, AuthorizationError
from smarthire_enterprise.services.security.api_keys import APIKeyService


def test_api_key_lifecycle_scopes_and_rotation() -> None:
    svc = APIKeyService()
    raw, rec = svc.create_key("ATS Sync", tenant_id="acme", scopes=("read:jobs", "read:candidates"))
    assert raw.startswith("sh_live_")
    assert rec.key_hash != raw

    verified = svc.verify_key(raw, required_scope="read:jobs")
    assert verified.id == rec.id
    assert verified.last_used_at is not None

    with pytest.raises(AuthorizationError):
        svc.verify_key(raw, required_scope="write:offers")

    new_raw, new_rec = svc.rotate_key(rec.id)
    assert new_rec.id != rec.id
    with pytest.raises(AuthenticationError, match="revoked"):
        svc.verify_key(raw)
    assert svc.verify_key(new_raw, required_scope="read:candidates").id == new_rec.id
