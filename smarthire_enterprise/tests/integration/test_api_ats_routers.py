"""Integration tests for ATS, Interviews, and Analytics FastAPI routers."""

from __future__ import annotations

from fastapi.testclient import TestClient

from smarthire_enterprise.api.app import create_app
from smarthire_enterprise.core.config import Settings


def test_ats_interviews_and_analytics_endpoints() -> None:
    app = create_app(Settings(environment="testing", database_url="sqlite:///:memory:"))
    client = TestClient(app)

    rec = client.post(
        "/api/v2/auth/register",
        json={"email": "rec@dev.io", "full_name": "Recruiter", "password": "Str0ng!Pass#2026", "role": "RECRUITER"},
    )
    token = rec.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    app_resp = client.post(
        "/api/v2/ats/applications",
        headers=headers,
        json={"job_id": "j1", "candidate_id": "c1", "match_score": 89.0},
    )
    assert app_resp.status_code == 201
    app_id = app_resp.json()["id"]

    tr_resp = client.post(
        f"/api/v2/ats/applications/{app_id}/stage",
        headers=headers,
        json={"target_stage": "HIRED", "reason": "Great interview"},
    )
    assert tr_resp.status_code == 200
    assert tr_resp.json()["stage"] == "HIRED"

    iv_resp = client.post(
        "/api/v2/interviews",
        headers=headers,
        json={
            "application_id": app_id,
            "job_id": "j1",
            "candidate_id": "c1",
            "interviewer_ids": ["iv_1"],
            "start_utc": "2026-07-10T15:00:00Z",
            "end_utc": "2026-07-10T15:45:00Z",
        },
    )
    assert iv_resp.status_code == 201
    iv_id = iv_resp.json()["id"]

    ics_resp = client.get(f"/api/v2/interviews/{iv_id}/ics", headers=headers)
    assert ics_resp.status_code == 200
    assert "BEGIN:VCALENDAR" in ics_resp.text

    exec_resp = client.get("/api/v2/analytics/executive", headers=headers)
    assert exec_resp.status_code == 200
    assert exec_resp.json()["hired_count"] == 1

    csv_resp = client.get("/api/v2/analytics/funnel.csv", headers=headers)
    assert csv_resp.status_code == 200
    assert "HIRED,1" in csv_resp.text
