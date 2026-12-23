"""Unit tests for CompensationBenchmarkService."""

from __future__ import annotations

from smarthire_enterprise.models.job import JobPosting
from smarthire_enterprise.services.jobs.compensation import CompensationBenchmarkService


def test_currency_conversion_and_market_benchmarking() -> None:
    svc = CompensationBenchmarkService()
    assert svc.normalize_to_annual(100.0, "hourly") == 208000.0
    assert svc.convert(100000.0, "EUR", "USD") == 108000.0

    job = JobPosting(
        company_id="cmp_1",
        recruiter_id="rec_1",
        title="Senior Backend Engineer",
        description="Build distributed Python systems with FastAPI and PostgreSQL.",
        location="Remote",
        salary_min=170000,
        salary_max=200000,
        currency="USD",
    )
    bench = svc.benchmark_job(job, role_family="engineering", seniority="senior")
    assert bench.competitiveness == "COMPETITIVE"
    assert bench.offered_midpoint_usd == 185000
    assert 40 <= bench.percentile_estimate <= 75
