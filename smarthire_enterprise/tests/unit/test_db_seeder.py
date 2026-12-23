"""Unit tests for EnterpriseDatasetSeeder."""

from __future__ import annotations

from smarthire_enterprise.db.engine import DatabaseEngine
from smarthire_enterprise.db.repositories import JobRepository
from smarthire_enterprise.db.seeder import EnterpriseDatasetSeeder


def test_deterministic_seeder_and_db_persistence() -> None:
    seeder = EnterpriseDatasetSeeder(seed=123)
    ds = seeder.generate(num_companies=2, num_jobs_per_company=3, num_candidates=10)
    assert len(ds.companies) == 2
    assert len(ds.jobs) == 6
    assert len(ds.candidates) == 10
    assert len(ds.applications) == 10
    assert len(ds.offers) >= 1

    db = DatabaseEngine("sqlite:///:memory:")
    seeder.seed_database(db, ds)
    with db.session_scope() as session:
        assert JobRepository(session).count() == 6
