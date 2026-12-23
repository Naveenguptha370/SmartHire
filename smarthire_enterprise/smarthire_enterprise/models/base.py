"""Base Pydantic models and reusable domain mixins."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field


def generate_id(prefix: str = "") -> str:
    """Generate a collision-resistant unique identifier with optional prefix."""
    raw = uuid.uuid4().hex[:16]
    return f"{prefix}_{raw}" if prefix else raw


def utc_now() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class EntityBase(BaseModel):
    """Base model for all SmartHire Enterprise domain entities."""

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        str_strip_whitespace=True,
        validate_assignment=True,
    )

    id: str = Field(default_factory=generate_id)


class TimestampMixin(BaseModel):
    """Tracks creation and modification timestamps in UTC."""

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    def touch(self) -> None:
        """Update the modification timestamp."""
        self.updated_at = utc_now()


class SoftDeleteMixin(BaseModel):
    """Supports non-destructive logical deletion."""

    is_deleted: bool = False
    deleted_at: datetime | None = None
    deleted_by: str | None = None

    def soft_delete(self, actor_id: str) -> None:
        """Mark the entity as logically deleted."""
        self.is_deleted = True
        self.deleted_at = utc_now()
        self.deleted_by = actor_id


class VersionedMixin(BaseModel):
    """Supports optimistic concurrency control via integer version."""

    version: int = Field(default=1, ge=1)

    def bump_version(self) -> None:
        """Increment entity version."""
        self.version += 1


class TenantScopedMixin(BaseModel):
    """Associates an entity with a specific enterprise tenant."""

    tenant_id: str = Field(default="default", min_length=1)
