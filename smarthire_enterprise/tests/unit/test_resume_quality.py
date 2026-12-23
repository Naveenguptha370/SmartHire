"""Unit tests for ResumeQualityAnalyzer."""

from __future__ import annotations

from smarthire_enterprise.services.parsing.quality_analyzer import ResumeQualityAnalyzer


def test_quality_analyzer_high_vs_low() -> None:
    analyzer = ResumeQualityAnalyzer()

    weak = "John Doe. I like coding."
    weak_rep = analyzer.analyze(weak)
    assert weak_rep.overall_score < 30
    assert len(weak_rep.suggestions) >= 4

    strong = """
    Alex Mercer
    alex@dev.io | 555-123-4567

    Summary
    Staff Python Engineer focused on distributed systems and ML infrastructure.

    Skills
    Python, FastAPI, PostgreSQL, Docker, Kubernetes, Redis, AWS

    Experience
    - Architected microservices platform serving 100k requests/min
    - Optimized database queries and reduced p99 latency by 45%
    - Automated CI/CD pipelines and scaled Kubernetes clusters by 3x
    - Mentored 6 engineers and delivered $250k in cloud cost savings

    Education
    B.S. Computer Science, UT Austin (2015 - 2019)
    """
    strong_rep = analyzer.analyze(strong)
    assert strong_rep.overall_score >= 70
    assert "architected" in strong_rep.action_verbs_found
    assert strong_rep.quantified_achievements >= 3
