"""Unit tests for SQLAlchemy repositories."""

from __future__ import annotations

from smarthire_enterprise.core.types import PaginationParams
from smarthire_enterprise.db.engine import ApplicationORM, DatabaseEngine, JobORM, UserORM
from smarthire_enterprise.db.repositories import (
    ApplicationRepository,
    JobRepository,
    UserRepository,
)


def test_repositories_crud_and_paginated_search() -> None:
    db = DatabaseEngine("sqlite:///:memory:")
    db.create_schema()

    with db.session_scope() as session:
        users = UserRepository(session)
        jobs = JobRepository(session)
        apps = ApplicationRepository(session)

        users.add(UserORM(id="u1", email="alex@dev.io", full_name="Alex", role="CANDIDATE"))
        assert users.get_by_email("ALEX@DEV.IO") is not None

        jobs.add(JobORM(id="j1", company_id="c1", recruiter_id="r1", title="Python Eng", description="...", location="Austin, TX", is_remote=True, status="PUBLISHED"))
        jobs.add(JobORM(id="j2", company_id="c1", recruiter_id="r1", title="Draft Role", description="...", location="NYC", is_remote=False, status="DRAFT"))

        res = jobs.search(status="PUBLISHED", is_remote=True, params=PaginationParams(page=1, page_size=10))
        assert res.total == 1
        assert res.items[0].id == "j1"

        apps.add(ApplicationORM(id="a1", job_id="j1", candidate_id="cnd_1"))
        assert len(apps.list_for_job("j1")) == 1
