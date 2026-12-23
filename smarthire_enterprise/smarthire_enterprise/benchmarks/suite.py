"""Performance benchmark suite for matching, search indexing, caching, and audit chain."""

from __future__ import annotations

import time
from dataclasses import dataclass

from smarthire_enterprise.db.cache import TTLLRUCache
from smarthire_enterprise.db.search_index import InvertedSearchIndex
from smarthire_enterprise.db.seeder import EnterpriseDatasetSeeder
from smarthire_enterprise.models.enums import AuditAction
from smarthire_enterprise.services.analytics.funnel import FunnelAnalyticsService
from smarthire_enterprise.services.candidate.skill_taxonomy import SkillTaxonomyService
from smarthire_enterprise.services.matching.scorer import (
    CandidateJobScorer,
    JobRequirementSpec,
)
from smarthire_enterprise.services.security.audit_chain import AuditChainService


@dataclass(frozen=True, slots=True)
class BenchmarkResult:
    """Throughput and latency measurement for a single subsystem benchmark."""

    name: str
    iterations: int
    total_ms: float
    ops_per_sec: float


class BenchmarkSuite:
    """Executes deterministic performance benchmarks across core SmartHire engines."""

    def run_all(self, *, scale: int = 50) -> list[BenchmarkResult]:
        """Run all benchmarks and return BenchmarkResult list."""
        seeder = EnterpriseDatasetSeeder(seed=42)
        ds = seeder.generate(num_companies=2, num_jobs_per_company=5, num_candidates=scale)

        results: list[BenchmarkResult] = []
        results.append(self._bench_taxonomy(scale * 4))
        results.append(self._bench_cache(scale * 10))
        results.append(self._bench_search_index(ds.jobs, scale * 2))
        results.append(self._bench_matching(ds.candidates, ds.jobs[0]))
        results.append(self._bench_audit_chain(scale * 2))
        results.append(self._bench_funnel(ds.applications, 20))
        return results

    @staticmethod
    def _measure(name: str, iterations: int, fn) -> BenchmarkResult:
        t0 = time.perf_counter()
        fn()
        elapsed_ms = max(0.001, (time.perf_counter() - t0) * 1000.0)
        ops = round((iterations / elapsed_ms) * 1000.0, 2)
        return BenchmarkResult(
            name=name,
            iterations=iterations,
            total_ms=round(elapsed_ms, 3),
            ops_per_sec=ops,
        )

    def _bench_taxonomy(self, iterations: int) -> BenchmarkResult:
        tax = SkillTaxonomyService()
        samples = ("py", "k8s", "reactjs", "postgres", "tf", "FastAPI")

        def _run() -> None:
            for i in range(iterations):
                tax.normalize(samples[i % len(samples)])

        return self._measure("skill_taxonomy_normalize", iterations, _run)

    def _bench_cache(self, iterations: int) -> BenchmarkResult:
        cache = TTLLRUCache(max_entries=512)

        def _run() -> None:
            for i in range(iterations):
                key = f"k:{i % 128}"
                cache.set(key, i)
                cache.get(key)

        return self._measure("ttl_lru_cache_set_get", iterations, _run)

    def _bench_search_index(self, jobs, queries: int) -> BenchmarkResult:
        idx = InvertedSearchIndex()
        for j in jobs:
            idx.index_document(j.id, {"title": (j.title, 3.0), "desc": (j.description, 1.0)})

        def _run() -> None:
            for _ in range(queries):
                idx.search("python fastapi kubernetes")

        return self._measure("inverted_search_index_query", queries, _run)

    def _bench_matching(self, candidates, job) -> BenchmarkResult:
        scorer = CandidateJobScorer()
        spec = JobRequirementSpec(
            job_id=job.id,
            title=job.title,
            description=job.description,
            required_skills=tuple(s.skill_name for s in job.skills if s.is_required),
            min_experience_years=job.experience_min,
            is_remote=job.is_remote,
        )

        def _run() -> None:
            for c in candidates:
                scorer.score(c, spec)

        return self._measure("candidate_job_compatibility_score", len(candidates), _run)

    def _bench_audit_chain(self, iterations: int) -> BenchmarkResult:
        chain = AuditChainService()

        def _run() -> None:
            for i in range(iterations):
                chain.record(
                    actor_id="bench",
                    action=AuditAction.CREATE,
                    entity_type="job",
                    entity_id=f"j_{i}",
                )
            chain.verify_integrity()

        return self._measure("audit_chain_append_and_verify", iterations, _run)

    def _bench_funnel(self, applications, iterations: int) -> BenchmarkResult:
        svc = FunnelAnalyticsService()

        def _run() -> None:
            for _ in range(iterations):
                svc.compute_funnel(applications)

        return self._measure("funnel_analytics_compute", iterations, _run)
