"""Integration tests for FastAPI application factory, middleware, and health endpoint."""

from __future__ import annotations

from fastapi.testclient import TestClient

from smarthire_enterprise.api.app import create_app
from smarthire_enterprise.core.config import Settings


def test_health_endpoint_and_correlation_headers() -> None:
    app = create_app(Settings(environment="testing", database_url="sqlite:///:memory:"))
    client = TestClient(app)

    resp = client.get("/api/v2/health", headers={"X-Correlation-ID": "req-xyz-1"})
    assert resp.status_code == 200
    assert resp.headers["X-Correlation-ID"] == "req-xyz-1"
    assert "X-Process-Time-Ms" in resp.headers
    body = resp.json()
    assert body["status"] == "HEALTHY"
    assert body["probes"][0]["name"] == "database"
