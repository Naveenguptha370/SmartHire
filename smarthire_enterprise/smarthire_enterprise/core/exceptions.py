"""Structured domain exception hierarchy for SmartHire Enterprise."""

from __future__ import annotations

from typing import Any


class SmartHireError(Exception):
    """Base exception for all SmartHire Enterprise domain and application errors."""

    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"

    def __init__(
        self,
        message: str,
        *,
        error_code: str | None = None,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if error_code is not None:
            self.error_code = error_code
        if status_code is not None:
            self.status_code = status_code
        self.details: dict[str, Any] = details or {}

    def to_dict(self) -> dict[str, Any]:
        """Serialize exception into a structured API error payload."""
        payload: dict[str, Any] = {
            "error": {
                "code": self.error_code,
                "message": self.message,
                "status": self.status_code,
            }
        }
        if self.details:
            payload["error"]["details"] = self.details
        return payload


class ValidationError(SmartHireError):
    """Raised when input data fails schema or domain validation."""

    status_code = 422
    error_code = "VALIDATION_ERROR"


class AuthenticationError(SmartHireError):
    """Raised when credentials or tokens are missing, invalid, or expired."""

    status_code = 401
    error_code = "AUTHENTICATION_ERROR"


class AuthorizationError(SmartHireError):
    """Raised when an authenticated principal lacks required permissions."""

    status_code = 403
    error_code = "AUTHORIZATION_ERROR"


class NotFoundError(SmartHireError):
    """Raised when a requested entity or resource does not exist."""

    status_code = 404
    error_code = "NOT_FOUND"


class ConflictError(SmartHireError):
    """Raised on duplicate entities, version mismatches, or scheduling conflicts."""

    status_code = 409
    error_code = "CONFLICT"


class RateLimitError(SmartHireError):
    """Raised when a client or tenant exceeds its configured request quota."""

    status_code = 429
    error_code = "RATE_LIMIT_EXCEEDED"


class WorkflowTransitionError(SmartHireError):
    """Raised when an illegal state machine transition is attempted."""

    status_code = 400
    error_code = "INVALID_WORKFLOW_TRANSITION"


class ParsingError(SmartHireError):
    """Raised when resume or document extraction/parsing fails."""

    status_code = 400
    error_code = "PARSING_ERROR"


class QuotaExceededError(SmartHireError):
    """Raised when a tenant exceeds its subscription plan limits."""

    status_code = 402
    error_code = "QUOTA_EXCEEDED"


class ExternalServiceError(SmartHireError):
    """Raised when an outbound webhook or integration fails."""

    status_code = 502
    error_code = "EXTERNAL_SERVICE_ERROR"


class ConfigurationError(SmartHireError):
    """Raised when application or plugin configuration is invalid."""

    status_code = 500
    error_code = "CONFIGURATION_ERROR"
