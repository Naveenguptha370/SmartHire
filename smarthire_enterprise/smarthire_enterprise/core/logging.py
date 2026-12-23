"""Structured logging with correlation IDs and automatic PII masking."""

from __future__ import annotations

import contextvars
import json
import logging
import re
import sys
from datetime import datetime, timezone
from typing import Any

_correlation_id_var: contextvars.ContextVar[str] = contextvars.ContextVar("correlation_id", default="-")

EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_PATTERN = re.compile(r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}(?!\d)")


def set_correlation_id(correlation_id: str) -> None:
    """Set the correlation ID for the current execution context."""
    _correlation_id_var.set(correlation_id)


def get_correlation_id() -> str:
    """Return the correlation ID for the current execution context."""
    return _correlation_id_var.get()


def mask_pii(text: str) -> str:
    """Redact email addresses and phone numbers from log strings."""
    masked = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", text)
    masked = PHONE_PATTERN.sub("[REDACTED_PHONE]", masked)
    return masked


class PIIMaskingFilter(logging.Filter):
    """Logging filter that injects correlation_id and redacts PII."""

    def __init__(self, mask_enabled: bool = True) -> None:
        super().__init__()
        self.mask_enabled = mask_enabled

    def filter(self, record: logging.LogRecord) -> bool:
        record.correlation_id = get_correlation_id()
        if self.mask_enabled and isinstance(record.msg, str):
            record.msg = mask_pii(record.msg)
            if record.args:
                record.msg = mask_pii(record.getMessage())
                record.args = ()
        return True


class JsonFormatter(logging.Formatter):
    """Emit structured JSON log records suitable for log aggregators."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "correlation_id": getattr(record, "correlation_id", "-"),
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload)


def configure_logging(
    level: str = "INFO",
    log_format: str = "console",
    mask_pii_enabled: bool = True,
) -> logging.Logger:
    """Configure root SmartHire logger and return it."""
    logger = logging.getLogger("smarthire")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.handlers.clear()

    handler = logging.StreamHandler(sys.stdout)
    if log_format == "json":
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(
            logging.Formatter("%(asctime)s | %(levelname)-8s | [%(correlation_id)s] %(name)s: %(message)s")
        )
    handler.addFilter(PIIMaskingFilter(mask_enabled=mask_pii_enabled))
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def get_logger(name: str) -> logging.Logger:
    """Return a child logger under the smarthire namespace."""
    return logging.getLogger(f"smarthire.{name}")
