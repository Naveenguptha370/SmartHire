"""SQLAlchemy 2.0 database engine with SQLite WAL optimization and ORM tables."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    Index,
    Integer,
    String,
    Text,
    create_engine,
    event,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class BaseORM(DeclarativeBase):
    """Declarative base for SmartHire Enterprise ORM tables."""


class UserORM(BaseORM):
    """Persisted user account table."""

    __tablename__ = "ent_users"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120))
    password_hash: Mapped[str] = mapped_column(String(255), default="")
    role: Mapped[str] = mapped_column(String(32), index=True)
    tenant_id: Mapped[str] = mapped_column(String(64), default="default", index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_suspended: Mapped[bool] = mapped_column(Boolean, default=False)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)


class CandidateORM(BaseORM):
    """Persisted candidate profile table."""

    __tablename__ = "ent_candidates"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255), index=True)
    headline: Mapped[str] = mapped_column(String(255), default="")
    location: Mapped[str] = mapped_column(String(120), default="", index=True)
    experience_years: Mapped[float] = mapped_column(Float, default=0.0, index=True)
    expected_salary: Mapped[int | None] = mapped_column(Integer, nullable=True)
    skills_json: Mapped[str] = mapped_column(Text, default="[]")
    tenant_id: Mapped[str] = mapped_column(String(64), default="default", index=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)


class JobORM(BaseORM):
    """Persisted job posting table."""

    __tablename__ = "ent_jobs"
    __table_args__ = (Index("ix_ent_jobs_tenant_status", "tenant_id", "status"),)

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    company_id: Mapped[str] = mapped_column(String(32), index=True)
    recruiter_id: Mapped[str] = mapped_column(String(32), index=True)
    department: Mapped[str] = mapped_column(String(100), default="Engineering")
    title: Mapped[str] = mapped_column(String(160))
    description: Mapped[str] = mapped_column(Text)
    location: Mapped[str] = mapped_column(String(120), index=True)
    is_remote: Mapped[bool] = mapped_column(Boolean, default=False)
    employment_type: Mapped[str] = mapped_column(String(32), default="FULL_TIME")
    salary_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    salary_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="DRAFT", index=True)
    skills_json: Mapped[str] = mapped_column(Text, default="[]")
    tenant_id: Mapped[str] = mapped_column(String(64), default="default")
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)


class ApplicationORM(BaseORM):
    """Persisted ATS application table."""

    __tablename__ = "ent_applications"
    __table_args__ = (Index("ix_ent_apps_job_cand", "job_id", "candidate_id"),)

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    job_id: Mapped[str] = mapped_column(String(32), index=True)
    candidate_id: Mapped[str] = mapped_column(String(32), index=True)
    stage: Mapped[str] = mapped_column(String(32), default="APPLIED", index=True)
    match_score: Mapped[float] = mapped_column(Float, default=0.0)
    source: Mapped[str] = mapped_column(String(64), default="direct")
    tenant_id: Mapped[str] = mapped_column(String(64), default="default", index=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)


class InterviewORM(BaseORM):
    """Persisted interview session table."""

    __tablename__ = "ent_interviews"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    application_id: Mapped[str] = mapped_column(String(32), index=True)
    job_id: Mapped[str] = mapped_column(String(32), index=True)
    candidate_id: Mapped[str] = mapped_column(String(32), index=True)
    mode: Mapped[str] = mapped_column(String(32), default="VIDEO")
    status: Mapped[str] = mapped_column(String(32), default="SCHEDULED")
    scheduled_start_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    scheduled_end_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    tenant_id: Mapped[str] = mapped_column(String(64), default="default", index=True)


class AuditLogORM(BaseORM):
    """Persisted tamper-evident audit log table."""

    __tablename__ = "ent_audit_logs"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    sequence: Mapped[int] = mapped_column(Integer, index=True)
    actor_id: Mapped[str] = mapped_column(String(64), index=True)
    action: Mapped[str] = mapped_column(String(64), index=True)
    entity_type: Mapped[str] = mapped_column(String(64), index=True)
    entity_id: Mapped[str] = mapped_column(String(64))
    tenant_id: Mapped[str] = mapped_column(String(64), default="default", index=True)
    prev_hash: Mapped[str] = mapped_column(String(64))
    entry_hash: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)


class DatabaseEngine:
    """Manages SQLAlchemy 2.0 engine, SQLite performance pragmas, and session lifecycle."""

    def __init__(self, database_url: str = "sqlite:///:memory:", *, echo: bool = False) -> None:
        connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
        self.engine = create_engine(database_url, echo=echo, connect_args=connect_args, future=True)
        if database_url.startswith("sqlite"):
            @event.listens_for(self.engine, "connect")
            def _set_sqlite_pragmas(dbapi_conn, _conn_record) -> None:
                cursor = dbapi_conn.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.execute("PRAGMA synchronous=NORMAL")
                cursor.execute("PRAGMA cache_size=-16000")
                cursor.close()
        self._session_factory = sessionmaker(bind=self.engine, expire_on_commit=False, class_=Session)

    def create_schema(self) -> None:
        """Create all ORM tables."""
        BaseORM.metadata.create_all(self.engine)

    def health_check(self) -> tuple[bool, str]:
        """Verify database connectivity with SELECT 1."""
        with self.engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "database connection healthy"

    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        """Provide a transactional SQLAlchemy session scope."""
        session = self._session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
