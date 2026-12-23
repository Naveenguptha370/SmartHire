"""Unit tests for smarthire_enterprise.core modules."""

from __future__ import annotations

from datetime import date

import pytest

from smarthire_enterprise.core.config import Settings, get_settings
from smarthire_enterprise.core.exceptions import (
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    NotFoundError,
    SmartHireError,
    ValidationError,
    WorkflowTransitionError,
)
from smarthire_enterprise.core.logging import configure_logging, get_correlation_id, mask_pii, set_correlation_id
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


def test_settings_defaults_and_validation(test_settings: Settings) -> None:
    assert test_settings.is_testing is True
    assert test_settings.is_production is False
    assert get_settings().app_name == "SmartHire Enterprise"

    with pytest.raises(ValueError, match="Production environment requires"):
        Settings(environment="production")


def test_exception_serialization() -> None:
    err = ValidationError("Invalid email", details={"field": "email"})
    payload = err.to_dict()
    assert payload["error"]["code"] == "VALIDATION_ERROR"
    assert payload["error"]["status"] == 422
    assert payload["error"]["details"] == {"field": "email"}

    assert AuthenticationError("bad token").status_code == 401
    assert AuthorizationError("forbidden").status_code == 403
    assert NotFoundError("missing").status_code == 404
    assert ConflictError("duplicate").status_code == 409
    assert WorkflowTransitionError("bad transition").status_code == 400
    assert issubclass(NotFoundError, SmartHireError)


def test_pagination_and_result_containers() -> None:
    params = PaginationParams(page=2, page_size=15, sort_order=SortOrder.ASC)
    assert params.offset == 15
    assert params.limit == 15

    page = PaginatedResult(items=["a", "b"], total=32, page=2, page_size=15)
    assert page.total_pages == 3
    assert page.has_next is True
    assert page.has_previous is True

    ok_res = Result.success({"id": 1})
    assert ok_res.ok and ok_res.value == {"id": 1}
    err_res: Result[dict] = Result.failure("boom", "BOOM")
    assert not err_res.ok and err_res.error_code == "BOOM"


def test_value_objects() -> None:
    m = Money(125000.5, "usd")
    assert m.formatted() == "USD 125,000.50"

    r1 = DateRange(date(2022, 1, 1), date(2023, 1, 1))
    r2 = DateRange(date(2022, 6, 1), date(2024, 1, 1))
    assert r1.months_between() == 12
    assert r1.overlaps(r2) is True

    loc = GeoLocation(city="Austin", state="TX", country="USA", is_remote=True)
    assert loc.display() == "Austin, TX, USA (Remote)"

    ctx = AuditContext(actor_id="u1", actor_role="ADMIN", correlation_id="req-123")
    assert ctx.tenant_id == "default"


def test_logging_and_pii_masking(capsys) -> None:
    set_correlation_id("corr-abc-123")
    assert get_correlation_id() == "corr-abc-123"
    assert "[REDACTED_EMAIL]" in mask_pii("Contact john.doe@example.com")
    assert "[REDACTED_PHONE]" in mask_pii("Call +1-555-123-4567 today")

    logger = configure_logging(level="INFO", log_format="json", mask_pii_enabled=True)
    logger.info("User jane@corp.io logged in")
    captured = capsys.readouterr()
    assert "corr-abc-123" in captured.out
    assert "jane@corp.io" not in captured.out
    assert "[REDACTED_EMAIL]" in captured.out
