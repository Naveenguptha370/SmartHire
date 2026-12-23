"""System health probes, latency diagnostics, and circuit-breaker resilience."""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone

from smarthire_enterprise.core.exceptions import ExternalServiceError


class CircuitBreaker:
    """Protects outbound integrations from cascading failures."""

    def __init__(self, failure_threshold: int = 3, recovery_timeout_seconds: float = 30.0) -> None:
        self._failure_threshold = failure_threshold
        self._recovery_timeout = recovery_timeout_seconds
        self._failure_count = 0
        self._state = "CLOSED"
        self._opened_at: float | None = None

    @property
    def state(self) -> str:
        if self._state == "OPEN" and self._opened_at is not None:
            if (time.monotonic() - self._opened_at) >= self._recovery_timeout:
                return "HALF_OPEN"
        return self._state

    def call(self, fn: Callable[[], object]) -> object:
        """Execute `fn` if circuit allows; track successes and failures."""
        current = self.state
        if current == "OPEN":
            raise ExternalServiceError("Circuit breaker is OPEN; call rejected")
        try:
            result = fn()
        except Exception:
            self._failure_count += 1
            if self._failure_count >= self._failure_threshold:
                self._state = "OPEN"
                self._opened_at = time.monotonic()
            raise
        else:
            self._failure_count = 0
            self._state = "CLOSED"
            self._opened_at = None
            return result


@dataclass(frozen=True, slots=True)
class HealthProbeResult:
    """Outcome of a single subsystem health probe."""

    name: str
    healthy: bool
    latency_ms: float
    detail: str = "ok"


@dataclass(frozen=True, slots=True)
class SystemDiagnosticsReport:
    """Aggregated platform health and diagnostics snapshot."""

    overall_status: str  # HEALTHY | DEGRADED | UNHEALTHY
    checked_at: datetime
    probes: tuple[HealthProbeResult, ...]


class HealthDiagnosticsService:
    """Runs registered subsystem health checks and measures latency."""

    def __init__(self) -> None:
        self._probes: dict[str, Callable[[], tuple[bool, str]]] = {}

    def register_probe(self, name: str, probe_fn: Callable[[], tuple[bool, str]]) -> None:
        """Register a health check callable returning (is_healthy, detail)."""
        self._probes[name] = probe_fn

    def run_diagnostics(self) -> SystemDiagnosticsReport:
        """Execute all registered probes and compute overall system status."""
        results: list[HealthProbeResult] = []
        for name, fn in sorted(self._probes.items()):
            t0 = time.perf_counter()
            try:
                healthy, detail = fn()
            except Exception as exc:
                healthy, detail = False, str(exc)
            latency = round((time.perf_counter() - t0) * 1000.0, 3)
            results.append(HealthProbeResult(name=name, healthy=healthy, latency_ms=latency, detail=detail))

        unhealthy_count = sum(1 for r in results if not r.healthy)
        if unhealthy_count == 0:
            overall = "HEALTHY"
        elif unhealthy_count < len(results):
            overall = "DEGRADED"
        else:
            overall = "UNHEALTHY"

        return SystemDiagnosticsReport(
            overall_status=overall,
            checked_at=datetime.now(timezone.utc),
            probes=tuple(results),
        )
