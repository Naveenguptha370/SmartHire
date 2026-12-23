"""Unit tests for DatabaseEngine and SQLAlchemy ORM schema."""

from __future__ import annotations

from smarthire_enterprise.db.engine import DatabaseEngine, JobORM, UserORM


def test_database_engine_schema_and_transactions() -> None:
    db = DatabaseEngine("sqlite:///:memory:")
    db.create_schema()
    ok, msg = db.health_check()
    assert ok is True and "healthy" in msg

    with db.session_scope() as session:
        session.add(UserORM(id="u1", email="alex@dev.io", full_name="Alex", role="CANDIDATE"))
        session.add(
            JobORM(
                id="j1",
                company_id="c1",
                recruiter_id="r1",
                title="Python Engineer",
                description="Build FastAPI services",
                location="Remote",
                status="PUBLISHED",
            )
        )

    with db.session_scope() as session:
        user = session.get(UserORM, "u1")
        job = session.get(JobORM, "j1")
        assert user is not None and user.email == "alex@dev.io"
        assert job is not None and job.status == "PUBLISHED"
