"""Unit tests for BenchmarkSuite."""

from __future__ import annotations

from smarthire_enterprise.benchmarks.suite import BenchmarkSuite


def test_benchmark_suite_runs_cleanly() -> None:
    results = BenchmarkSuite().run_all(scale=10)
    assert len(results) == 6
    for res in results:
        assert res.iterations > 0
        assert res.total_ms > 0
        assert res.ops_per_sec > 0
