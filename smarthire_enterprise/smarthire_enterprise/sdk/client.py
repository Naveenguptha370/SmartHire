"""Typed Python SDK client for SmartHire Enterprise v2 REST API."""

from __future__ import annotations

import uuid
from typing import Any

import httpx

from smarthire_enterprise.core.exceptions import SmartHireError


class SmartHireClient:
    """Ergonomic Python client for interacting with SmartHire Enterprise API."""

    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        *,
        transport: httpx.BaseTransport | None = None,
        client: Any = None,
        access_token: str | None = None,
        timeout: float = 15.0,
    ) -> None:
        self._client = client or httpx.Client(
            base_url=base_url,
            transport=transport,
            timeout=timeout,
        )
        self._access_token = access_token
        self._refresh_token: str | None = None

    def set_token(self, access_token: str, refresh_token: str | None = None) -> None:
        """Set or update Bearer JWT tokens."""
        self._access_token = access_token
        if refresh_token is not None:
            self._refresh_token = refresh_token

    def _headers(self, correlation_id: str | None = None) -> dict[str, str]:
        headers = {"X-Correlation-ID": correlation_id or uuid.uuid4().hex[:12]}
        if self._access_token:
            headers["Authorization"] = f"Bearer {self._access_token}"
        return headers

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        headers = kwargs.pop("headers", {})
        merged = {**self._headers(), **headers}
        resp = self._client.request(method, path, headers=merged, **kwargs)
        if resp.status_code >= 400:
            try:
                err = resp.json().get("error", {})
                raise SmartHireError(
                    err.get("message", resp.text),
                    error_code=err.get("code", "API_ERROR"),
                    status_code=resp.status_code,
                    details=err.get("details"),
                )
            except ValueError as exc:
                raise SmartHireError(resp.text, status_code=resp.status_code) from exc
        if resp.headers.get("content-type", "").startswith("application/json"):
            return resp.json()
        return resp.text

    def health(self) -> dict[str, Any]:
        return self._request("GET", "/api/v2/health")

    def register(
        self,
        *,
        email: str,
        full_name: str,
        password: str,
        role: str = "CANDIDATE",
        tenant_id: str = "default",
    ) -> dict[str, Any]:
        data = self._request(
            "POST",
            "/api/v2/auth/register",
            json={
                "email": email,
                "full_name": full_name,
                "password": password,
                "role": role,
                "tenant_id": tenant_id,
            },
        )
        self.set_token(data["access_token"], data["refresh_token"])
        return data

    def login(self, *, email: str, password: str) -> dict[str, Any]:
        data = self._request("POST", "/api/v2/auth/login", json={"email": email, "password": password})
        self.set_token(data["access_token"], data["refresh_token"])
        return data

    def me(self) -> dict[str, Any]:
        return self._request("GET", "/api/v2/auth/me")

    def create_candidate(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/api/v2/candidates", json=payload)

    def get_candidate_completeness(self, candidate_id: str) -> dict[str, Any]:
        return self._request("GET", f"/api/v2/candidates/{candidate_id}/completeness")

    def analyze_resume(self, raw_text: str) -> dict[str, Any]:
        return self._request("POST", "/api/v2/candidates/analyze-resume", json={"raw_text": raw_text})

    def create_job(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/api/v2/jobs", json=payload)

    def publish_job(self, job_id: str) -> dict[str, Any]:
        return self._request("POST", f"/api/v2/jobs/{job_id}/publish")

    def search_jobs(self, query: str = "") -> dict[str, Any]:
        return self._request("GET", "/api/v2/jobs/search", params={"q": query})

    def match_candidates(self, job_id: str, top_k: int = 10) -> dict[str, Any]:
        return self._request("GET", f"/api/v2/jobs/{job_id}/matches", params={"top_k": top_k})

    def submit_application(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/api/v2/ats/applications", json=payload)

    def transition_stage(self, application_id: str, target_stage: str, reason: str = "") -> dict[str, Any]:
        return self._request(
            "POST",
            f"/api/v2/ats/applications/{application_id}/stage",
            json={"target_stage": target_stage, "reason": reason},
        )

    def schedule_interview(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/api/v2/interviews", json=payload)

    def export_interview_ics(self, session_id: str) -> str:
        return str(self._request("GET", f"/api/v2/interviews/{session_id}/ics"))

    def executive_analytics(self, period_label: str = "current") -> dict[str, Any]:
        return self._request("GET", "/api/v2/analytics/executive", params={"period_label": period_label})

    def admin_overview(self) -> dict[str, Any]:
        return self._request("GET", "/api/v2/admin/overview")
