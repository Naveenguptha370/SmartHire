"""Scoped API key generation, SHA-256 hashed storage, verification, and rotation."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from smarthire_enterprise.core.exceptions import AuthenticationError, AuthorizationError, NotFoundError
from smarthire_enterprise.models.base import generate_id


@dataclass
class APIKeyRecord:
    """Stored API key metadata (plaintext secret is never persisted)."""

    name: str
    key_prefix: str
    key_hash: str
    tenant_id: str
    scopes: tuple[str, ...] = ("read:jobs",)
    id: str = field(default_factory=lambda: generate_id("key"))
    expires_at: datetime | None = None
    revoked: bool = False
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    last_used_at: datetime | None = None


class APIKeyService:
    """Issues, verifies, rotates, and revokes scoped machine-to-machine API keys."""

    def __init__(self) -> None:
        self._keys: dict[str, APIKeyRecord] = {}
        self._by_prefix: dict[str, APIKeyRecord] = {}

    @staticmethod
    def _hash_key(raw_key: str) -> str:
        return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

    def create_key(
        self,
        name: str,
        *,
        tenant_id: str = "default",
        scopes: tuple[str, ...] = ("read:jobs",),
        ttl_days: int | None = 90,
    ) -> tuple[str, APIKeyRecord]:
        """Generate a new API key and return (plaintext_key_once, record)."""
        prefix = f"sh_live_{secrets.token_hex(4)}"
        secret = secrets.token_urlsafe(24)
        raw_key = f"{prefix}.{secret}"
        expires_at = (
            datetime.now(timezone.utc) + timedelta(days=ttl_days)
            if ttl_days is not None
            else None
        )
        record = APIKeyRecord(
            name=name.strip(),
            key_prefix=prefix,
            key_hash=self._hash_key(raw_key),
            tenant_id=tenant_id,
            scopes=scopes,
            expires_at=expires_at,
        )
        self._keys[record.id] = record
        self._by_prefix[prefix] = record
        return raw_key, record

    def verify_key(
        self,
        raw_key: str,
        *,
        required_scope: str | None = None,
        now: datetime | None = None,
    ) -> APIKeyRecord:
        """Validate plaintext API key against stored hash, expiry, revocation, and scope."""
        prefix, sep, _ = raw_key.partition(".")
        if not sep or prefix not in self._by_prefix:
            raise AuthenticationError("Invalid API key")

        record = self._by_prefix[prefix]
        if record.revoked:
            raise AuthenticationError("API key has been revoked")

        ts = now or datetime.now(timezone.utc)
        if record.expires_at is not None and ts > record.expires_at:
            raise AuthenticationError("API key has expired")

        candidate_hash = self._hash_key(raw_key)
        if not hmac.compare_digest(candidate_hash, record.key_hash):
            raise AuthenticationError("Invalid API key")

        if required_scope and required_scope not in record.scopes and "*" not in record.scopes:
            raise AuthorizationError(f"API key lacks required scope '{required_scope}'")

        record.last_used_at = ts
        return record

    def revoke_key(self, key_id: str) -> APIKeyRecord:
        """Revoke an API key by ID."""
        if key_id not in self._keys:
            raise NotFoundError(f"APIKeyRecord {key_id} not found")
        rec = self._keys[key_id]
        rec.revoked = True
        return rec

    def rotate_key(self, key_id: str) -> tuple[str, APIKeyRecord]:
        """Revoke an existing key and issue a replacement with identical scopes and tenant."""
        old = self.revoke_key(key_id)
        return self.create_key(
            old.name,
            tenant_id=old.tenant_id,
            scopes=old.scopes,
        )
