"""Core configuration, exceptions, logging, and shared types for SmartHire Enterprise."""

from smarthire_enterprise.core.config import Settings, get_settings
from smarthire_enterprise.core.exceptions import (
    AuthenticationError,
    AuthorizationError,
    ConfigurationError,
    ConflictError,
    ExternalServiceError,
    NotFoundError,
    ParsingError,
    QuotaExceededError,
    RateLimitError,
    SmartHireError,
    ValidationError,
    WorkflowTransitionError,
)
from smarthire_enterprise.core.logging import configure_logging, get_logger, set_correlation_id
from smarthire_enterprise.core.types import (
    AuditContext,
    DateRange,
    GeoLocation,
    Money,
    PaginatedResult,
    PaginationParams,
    Result,
    SortOrder,
)

__all__ = [
    "Settings",
    "get_settings",
    "SmartHireError",
    "ValidationError",
    "AuthenticationError",
    "AuthorizationError",
    "NotFoundError",
    "ConflictError",
    "RateLimitError",
    "WorkflowTransitionError",
    "ParsingError",
    "QuotaExceededError",
    "ExternalServiceError",
    "ConfigurationError",
    "configure_logging",
    "get_logger",
    "set_correlation_id",
    "AuditContext",
    "DateRange",
    "GeoLocation",
    "Money",
    "PaginatedResult",
    "PaginationParams",
    "Result",
    "SortOrder",
]
