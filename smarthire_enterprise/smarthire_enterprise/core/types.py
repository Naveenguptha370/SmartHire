"""Shared value objects, pagination primitives, and generic Result containers."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import Enum
from typing import Generic, TypeVar

T = TypeVar("T")


class SortOrder(str, Enum):
    """Sort direction for paginated queries."""

    ASC = "asc"
    DESC = "desc"


@dataclass(frozen=True, slots=True)
class PaginationParams:
    """Validated pagination and sorting parameters."""

    page: int = 1
    page_size: int = 20
    sort_by: str = "created_at"
    sort_order: SortOrder = SortOrder.DESC

    def __post_init__(self) -> None:
        if self.page < 1:
            raise ValueError("page must be >= 1")
        if not 1 <= self.page_size <= 500:
            raise ValueError("page_size must be between 1 and 500")

    @property
    def offset(self) -> int:
        """Return zero-based SQL/slice offset."""
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        """Return maximum number of items to return."""
        return self.page_size


@dataclass(frozen=True, slots=True)
class PaginatedResult(Generic[T]):
    """Standardized paginated response envelope."""

    items: list[T]
    total: int
    page: int
    page_size: int

    @property
    def total_pages(self) -> int:
        """Total number of pages available."""
        if self.total <= 0:
            return 0
        return (self.total + self.page_size - 1) // self.page_size

    @property
    def has_next(self) -> bool:
        """Return True if a subsequent page exists."""
        return self.page < self.total_pages

    @property
    def has_previous(self) -> bool:
        """Return True if a preceding page exists."""
        return self.page > 1


@dataclass(frozen=True, slots=True)
class Result(Generic[T]):
    """Functional success/failure wrapper for service operations."""

    ok: bool
    value: T | None = None
    error: str | None = None
    error_code: str | None = None

    @classmethod
    def success(cls, value: T) -> Result[T]:
        """Create a successful result."""
        return cls(ok=True, value=value)

    @classmethod
    def failure(cls, error: str, error_code: str = "OPERATION_FAILED") -> Result[T]:
        """Create a failed result."""
        return cls(ok=False, error=error, error_code=error_code)


@dataclass(frozen=True, slots=True)
class Money:
    """Immutable monetary amount with ISO-4217 currency code."""

    amount: float
    currency: str = "USD"

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValueError("Money amount cannot be negative")
        if len(self.currency) != 3 or not self.currency.isalpha():
            raise ValueError("Currency must be a 3-letter ISO code")

    def formatted(self) -> str:
        """Return human-readable currency string."""
        return f"{self.currency.upper()} {self.amount:,.2f}"


@dataclass(frozen=True, slots=True)
class DateRange:
    """Inclusive date range with overlap and duration helpers."""

    start: date
    end: date | None = None

    def __post_init__(self) -> None:
        if self.end is not None and self.end < self.start:
            raise ValueError("DateRange end cannot precede start")

    def months_between(self, reference: date | None = None) -> int:
        """Calculate approximate whole months covered by this range."""
        effective_end = self.end or reference or date.today()
        if effective_end < self.start:
            return 0
        return (effective_end.year - self.start.year) * 12 + (effective_end.month - self.start.month)

    def overlaps(self, other: DateRange, reference: date | None = None) -> bool:
        """Return True if two date ranges overlap."""
        ref = reference or date.today()
        a_end = self.end or ref
        b_end = other.end or ref
        return self.start <= b_end and other.start <= a_end


@dataclass(frozen=True, slots=True)
class GeoLocation:
    """Normalized geographic location value object."""

    city: str = ""
    state: str = ""
    country: str = ""
    is_remote: bool = False
    timezone: str = "UTC"

    def display(self) -> str:
        """Return formatted location display string."""
        parts = [p for p in (self.city, self.state, self.country) if p]
        base = ", ".join(parts) if parts else "Unspecified"
        return f"{base} (Remote)" if self.is_remote and parts else ("Remote" if self.is_remote else base)


@dataclass(frozen=True, slots=True)
class AuditContext:
    """Contextual metadata attached to mutating operations."""

    actor_id: str
    actor_role: str
    tenant_id: str = "default"
    ip_address: str = "127.0.0.1"
    correlation_id: str = ""
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
