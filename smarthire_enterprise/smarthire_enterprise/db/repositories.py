"""Generic and domain-specific SQLAlchemy 2.0 repositories with pagination."""

from __future__ import annotations

from typing import Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from smarthire_enterprise.core.exceptions import NotFoundError
from smarthire_enterprise.core.types import PaginatedResult, PaginationParams
from smarthire_enterprise.db.engine import ApplicationORM, CandidateORM, JobORM, UserORM

ModelT = TypeVar("ModelT")


class SQLAlchemyRepository(Generic[ModelT]):
    """Generic repository providing CRUD and paginated queries."""

    def __init__(self, session: Session, model_cls: type[ModelT]) -> None:
        self._session = session
        self._model = model_cls

    def get(self, entity_id: str) -> ModelT:
        """Fetch an entity by primary key or raise NotFoundError."""
        obj = self._session.get(self._model, entity_id)
        if obj is None:
            raise NotFoundError(f"{self._model.__name__} {entity_id} not found")
        return obj

    def add(self, entity: ModelT) -> ModelT:
        """Stage a new ORM entity in the current session."""
        self._session.add(entity)
        self._session.flush()
        return entity

    def delete(self, entity_id: str) -> None:
        """Hard-delete an entity by ID."""
        obj = self.get(entity_id)
        self._session.delete(obj)
        self._session.flush()

    def count(self) -> int:
        """Return total row count."""
        stmt = select(func.count()).select_from(self._model)
        return int(self._session.execute(stmt).scalar_one())

    def list_paginated(self, params: PaginationParams) -> PaginatedResult[ModelT]:
        """Return a PaginatedResult envelope."""
        total = self.count()
        stmt = select(self._model).offset(params.offset).limit(params.limit)
        items = list(self._session.execute(stmt).scalars().all())
        return PaginatedResult(items=items, total=total, page=params.page, page_size=params.page_size)


class UserRepository(SQLAlchemyRepository[UserORM]):
    """User account repository with email lookup."""

    def __init__(self, session: Session) -> None:
        super().__init__(session, UserORM)

    def get_by_email(self, email: str) -> UserORM | None:
        stmt = select(UserORM).where(UserORM.email == email.strip().lower())
        return self._session.execute(stmt).scalar_one_or_none()


class CandidateRepository(SQLAlchemyRepository[CandidateORM]):
    """Candidate profile repository."""

    def __init__(self, session: Session) -> None:
        super().__init__(session, CandidateORM)

    def list_by_tenant(self, tenant_id: str, params: PaginationParams) -> PaginatedResult[CandidateORM]:
        base = select(CandidateORM).where(
            CandidateORM.tenant_id == tenant_id, CandidateORM.is_deleted.is_(False)
        )
        total = int(
            self._session.execute(select(func.count()).select_from(base.subquery())).scalar_one()
        )
        items = list(self._session.execute(base.offset(params.offset).limit(params.limit)).scalars().all())
        return PaginatedResult(items=items, total=total, page=params.page, page_size=params.page_size)


class JobRepository(SQLAlchemyRepository[JobORM]):
    """Job posting repository with multi-filter paginated search."""

    def __init__(self, session: Session) -> None:
        super().__init__(session, JobORM)

    def search(
        self,
        *,
        status: str | None = "PUBLISHED",
        location: str | None = None,
        is_remote: bool | None = None,
        params: PaginationParams | None = None,
    ) -> PaginatedResult[JobORM]:
        p = params or PaginationParams()
        stmt = select(JobORM).where(JobORM.is_deleted.is_(False))
        if status:
            stmt = stmt.where(JobORM.status == status)
        if location:
            stmt = stmt.where(JobORM.location.ilike(f"%{location.strip()}%"))
        if is_remote is not None:
            stmt = stmt.where(JobORM.is_remote.is_(is_remote))

        total = int(
            self._session.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
        )
        items = list(self._session.execute(stmt.offset(p.offset).limit(p.limit)).scalars().all())
        return PaginatedResult(items=items, total=total, page=p.page, page_size=p.page_size)


class ApplicationRepository(SQLAlchemyRepository[ApplicationORM]):
    """ATS application repository."""

    def __init__(self, session: Session) -> None:
        super().__init__(session, ApplicationORM)

    def list_for_job(self, job_id: str) -> list[ApplicationORM]:
        stmt = select(ApplicationORM).where(
            ApplicationORM.job_id == job_id, ApplicationORM.is_deleted.is_(False)
        )
        return list(self._session.execute(stmt).scalars().all())
