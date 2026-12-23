"""Unit tests for PasswordPolicyValidator and PasswordService."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import AuthenticationError, ValidationError
from smarthire_enterprise.services.security.passwords import PasswordService


def test_password_policy_hashing_and_lockout() -> None:
    svc = PasswordService(rounds=4)

    with pytest.raises(ValidationError):
        svc.hash_password("weak", email="alex@dev.io")

    hashed = svc.hash_password("Str0ng!Pass#2026", email="alex@dev.io")
    assert svc.verify_password("Str0ng!Pass#2026", hashed) is True
    assert svc.verify_password("Wrong!Pass#2026", hashed) is False

    for _ in range(3):
        assert svc.authenticate_with_lockout("alex@dev.io", "bad", hashed, max_attempts=3) is False

    with pytest.raises(AuthenticationError, match="locked"):
        svc.authenticate_with_lockout("alex@dev.io", "Str0ng!Pass#2026", hashed, max_attempts=3)
