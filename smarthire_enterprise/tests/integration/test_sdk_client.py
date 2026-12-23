"""Integration tests for SmartHireClient SDK against FastAPI TestClient."""

from __future__ import annotations

from fastapi.testclient import TestClient

from smarthire_enterprise.api.app import create_app
from smarthire_enterprise.core.config import Settings
from smarthire_enterprise.sdk.client import SmartHireClient


def test_sdk_client_end_to_end() -> None:
    app = create_app(Settings(environment="testing", database_url="sqlite:///:memory:"))
    sdk = SmartHireClient(client=TestClient(app))

    assert sdk.health()["status"] == "HEALTHY"
    sdk.register(email="rec@sdk.dev", full_name="SDK Recruiter", password="Str0ng!Pass#2026", role="RECRUITER")
    assert sdk.me()["email"] == "rec@sdk.dev"

    job = sdk.create_job(
        {
            "title": "Python SDK Engineer",
            "description": "Build typed Python SDKs and FastAPI services.",
            "required_skills": ["Python", "FastAPI"],
        }
    )
    pub = sdk.publish_job(job["id"])
    assert pub["status"] == "PUBLISHED"
    assert len(sdk.search_jobs("FastAPI")["items"]) == 1
