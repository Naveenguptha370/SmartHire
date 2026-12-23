"""Integration tests for Admin & Enterprise FastAPI router."""

from __future__ import annotations

from fastapi.testclient import TestClient

from smarthire_enterprise.api.app import create_app
from smarthire_enterprise.core.config import Settings


def test_admin_overview_suspend_audit_and_tenants() -> None:
    app = create_app(Settings(environment="testing", database_url="sqlite:///:memory:"))
    client = TestClient(app)

    adm = client.post(
        "/api/v2/auth/register",
        json={"email": "admin@smarthire.dev", "full_name": "Admin", "password": "Str0ng!Pass#2026", "role": "ADMIN"},
    )
    cand = client.post(
        "/api/v2/auth/register",
        json={"email": "cand@dev.io", "full_name": "Cand", "password": "Str0ng!Pass#2026", "role": "CANDIDATE"},
    )
    adm_headers = {"Authorization": f"Bearer {adm.json()['access_token']}"}
    cand_headers = {"Authorization": f"Bearer {cand.json()['access_token']}"}
    cand_id = cand.json()["user"]["id"]

    # Candidate forbidden from admin overview
    assert client.get("/api/v2/admin/overview", headers=cand_headers).status_code == 403

    susp = client.post(
        f"/api/v2/admin/users/{cand_id}/suspend",
        headers=adm_headers,
        json={"reason": "Spam"},
    )
    assert susp.status_code == 200
    assert susp.json()["is_suspended"] is True

    ov = client.get("/api/v2/admin/overview", headers=adm_headers).json()
    assert ov["suspended_users"] == 1
    assert ov["audit_chain_valid"] is True

    t_resp = client.post(
        "/api/v2/admin/tenants",
        headers=adm_headers,
        json={"name": "CloudScale", "slug": "cloudscale", "plan": "ENTERPRISE"},
    )
    assert t_resp.status_code == 201
    assert t_resp.json()["slug"] == "cloudscale"
