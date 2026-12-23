"""FastAPI application factory, exception handlers, and correlation-ID middleware."""

from __future__ import annotations

import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from smarthire_enterprise.api.routers import admin, analytics, ats, auth, candidates, interviews, jobs
from smarthire_enterprise.api.state import AppState
from smarthire_enterprise.core.config import Settings
from smarthire_enterprise.core.exceptions import SmartHireError
from smarthire_enterprise.core.logging import set_correlation_id


def create_app(settings: Settings | None = None) -> FastAPI:
    """Construct and configure the SmartHire Enterprise FastAPI application."""
    state = AppState(settings=settings)
    app = FastAPI(
        title=state.settings.app_name,
        version=state.settings.app_version,
        description="SmartHire Enterprise Recruitment, ATS, Resume Intelligence & Analytics API",
    )
    app.state.container = state

    @app.middleware("http")
    async def correlation_and_timing_middleware(request: Request, call_next):
        corr_id = request.headers.get("X-Correlation-ID") or uuid.uuid4().hex[:12]
        set_correlation_id(corr_id)
        t0 = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        response.headers["X-Correlation-ID"] = corr_id
        response.headers["X-Process-Time-Ms"] = str(elapsed_ms)
        return response

    @app.exception_handler(SmartHireError)
    async def smarthire_error_handler(_request: Request, exc: SmartHireError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content=exc.to_dict())

    @app.get("/api/v2/health", tags=["System"])
    def health_check() -> dict[str, object]:
        diag = state.admin.diagnostics.run_diagnostics()
        return {
            "status": diag.overall_status,
            "version": state.settings.app_version,
            "environment": state.settings.environment,
            "probes": [
                {"name": p.name, "healthy": p.healthy, "latency_ms": p.latency_ms}
                for p in diag.probes
            ],
        }

    app.include_router(auth.router)
    app.include_router(candidates.router)
    app.include_router(jobs.router)
    app.include_router(ats.router)
    app.include_router(interviews.router)
    app.include_router(analytics.router)
    app.include_router(admin.router)

    return app
