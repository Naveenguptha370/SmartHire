"""User account, session, preference, and permission grant models."""

from __future__ import annotations

from datetime import datetime

from pydantic import EmailStr, Field

from smarthire_enterprise.models.base import (
    EntityBase,
    SoftDeleteMixin,
    TenantScopedMixin,
    TimestampMixin,
    generate_id,
    utc_now,
)
from smarthire_enterprise.models.enums import UserRole


class UserPreferences(EntityBase):
    """Per-user notification, UI, and privacy preferences."""

    email_notifications: bool = True
    in_app_notifications: bool = True
    weekly_digest: bool = True
    timezone: str = "UTC"
    locale: str = "en-US"
    allow_recruiter_discovery: bool = True


class UserAccount(EntityBase, TimestampMixin, SoftDeleteMixin, TenantScopedMixin):
    """Core authenticated user entity."""

    id: str = Field(default_factory=lambda: generate_id("usr"))
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password_hash: str = ""
    role: UserRole = UserRole.CANDIDATE
    is_active: bool = True
    is_suspended: bool = False
    is_verified: bool = False
    mfa_enabled: bool = False
    last_login_at: datetime | None = None
    failed_login_attempts: int = Field(default=0, ge=0)
    preferences: UserPreferences = Field(default_factory=UserPreferences)

    def suspend(self) -> None:
        """Suspend the user account."""
        self.is_suspended = True
        self.is_active = False
        self.touch()

    def reactivate(self) -> None:
        """Restore a suspended user account."""
        self.is_suspended = False
        self.is_active = True
        self.failed_login_attempts = 0
        self.touch()

    def record_login(self) -> None:
        """Record a successful login event."""
        self.last_login_at = utc_now()
        self.failed_login_attempts = 0
        self.touch()


class UserSession(EntityBase, TimestampMixin, TenantScopedMixin):
    """Active refresh-token session record."""

    id: str = Field(default_factory=lambda: generate_id("ses"))
    user_id: str
    refresh_token_jti: str
    ip_address: str = "127.0.0.1"
    user_agent: str = "unknown"
    expires_at: datetime
    revoked: bool = False
    revoked_at: datetime | None = None

    def revoke(self) -> None:
        """Revoke this session."""
        self.revoked = True
        self.revoked_at = utc_now()
        self.touch()


class PermissionGrant(EntityBase, TimestampMixin, TenantScopedMixin):
    """Explicit fine-grained permission grant or override for a user."""

    id: str = Field(default_factory=lambda: generate_id("prm"))
    user_id: str
    resource: str
    action: str
    scope: str = "own"
    granted_by: str
    expires_at: datetime | None = None
