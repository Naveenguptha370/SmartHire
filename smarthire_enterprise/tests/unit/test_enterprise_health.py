"""Unit tests for CircuitBreaker and HealthDiagnosticsService."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import ExternalServiceError
from smarthire_enterprise.services.enterprise.health_diagnostics import (
    CircuitBreaker,
    HealthDiagnosticsService,
)


def test_circuit_breaker_and_health_probes() -> None:
    cb = CircuitBreaker(failure_threshold=2, recovery_timeout_seconds=60.0)

    def _fail() -> None:
        raise RuntimeError("downstream timeout")

    with pytest.raises(RuntimeError):
        cb.call(_fail)
    with pytest.raises(RuntimeError):
        cb.call(_fail)
    assert cb.state == "OPEN"
    with pytest.raises(ExternalServiceError, match="OPEN"):
        cb.call(lambda: "ok")

    diag = HealthDiagnosticsService()
    diag.register_probe("database", lambda: (True, "sqlite ok"))
    diag.register_probe("webhook_relay", lambda: (False, "circuit open"))
    rep = diag.run_diagnostics()
    assert rep.overall_status == "DEGRADED"
    assert len(rep.probes) == 2
