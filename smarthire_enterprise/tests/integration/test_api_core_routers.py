"""Integration tests for Auth, Candidate, and Job/Matching FastAPI routers."""

from __future__ import annotations

from fastapi.testclient import TestClient

from smarthire_enterprise.api.app import create_app
from smarthire_enterprise.core.config import Settings


def test_auth_candidate_job_and_matching_endpoints() -> None:
    app = create_app(Settings(environment="testing", database_url="sqlite:///:memory:"))
    client = TestClient(app)

    # 1. Register candidate & recruiter
    cand_reg = client.post(
        "/api/v2/auth/register",
        json={
            "email": "alex@dev.io",
            "full_name": "Alex Mercer",
            "password": "Str0ng!Pass#2026",
            "role": "CANDIDATE",
        },
    )
    assert cand_reg.status_code == 201
    cand_token = cand_reg.json()["access_token"]

    rec_reg = client.post(
        "/api/v2/auth/register",
        json={
            "email": "rec@technova.dev",
            "full_name": "Recruiter One",
            "password": "Str0ng!Pass#2026",
            "role": "RECRUITER",
        },
    )
    assert rec_reg.status_code == 201
    rec_token = rec_reg.json()["access_token"]

    # 2. Candidate creates profile & checks completeness
    c_resp = client.post(
        "/api/v2/candidates",
        headers={"Authorization": f"Bearer {cand_token}"},
        json={
            "full_name": "Alex Mercer",
            "email": "alex@dev.io",
            "headline": "Senior Python Engineer",
            "bio": "Building FastAPI and PostgreSQL systems for 6 years.",
            "location": "Austin, TX",
            "experience_years": 6.0,
            "skills": ["Python", "FastAPI", "PostgreSQL"],
        },
    )
    assert c_resp.status_code == 201
    cand_id = c_resp.json()["id"]

    comp_resp = client.get(
        f"/api/v2/candidates/{cand_id}/completeness",
        headers={"Authorization": f"Bearer {cand_token}"},
    )
    assert comp_resp.status_code == 200
    assert comp_resp.json()["score"] >= 55

    # 3. Recruiter creates, publishes, searches, and matches job
    j_resp = client.post(
        "/api/v2/jobs",
        headers={"Authorization": f"Bearer {rec_token}"},
        json={
            "title": "Staff Python Engineer",
            "description": "Build scalable FastAPI microservices with PostgreSQL.",
            "required_skills": ["Python", "FastAPI", "PostgreSQL"],
        },
    )
    assert j_resp.status_code == 201
    job_id = j_resp.json()["id"]

    assert client.post(f"/api/v2/jobs/{job_id}/publish", headers={"Authorization": f"Bearer {rec_token}"}).status_code == 200
    assert len(client.get("/api/v2/jobs/search?q=FastAPI").json()["items"]) == 1

    m_resp = client.get(f"/api/v2/jobs/{job_id}/matches", headers={"Authorization": f"Bearer {rec_token}"})
    assert m_resp.status_code == 200
    assert m_resp.json()["matches"][0]["candidate_id"] == cand_id
