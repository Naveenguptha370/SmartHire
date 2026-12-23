"""Curated multi-domain technical and behavioral assessment question bank."""

from __future__ import annotations

from dataclasses import dataclass, field

from smarthire_enterprise.models.base import generate_id


@dataclass(frozen=True, slots=True)
class AssessmentQuestion:
    """Single assessment question with difficulty, domain, and grading key."""

    domain: str
    difficulty: str  # EASY | MEDIUM | HARD
    prompt: str
    question_type: str = "mcq"  # mcq | keyword_rubric
    options: tuple[str, ...] = ()
    correct_option: str = ""
    rubric_keywords: tuple[str, ...] = ()
    points: int = 10
    estimated_minutes: int = 3
    id: str = field(default_factory=lambda: generate_id("aqn"))


_DEFAULT_QUESTIONS: tuple[AssessmentQuestion, ...] = (
    AssessmentQuestion(
        domain="python",
        difficulty="EASY",
        prompt="Which built-in Python data structure provides O(1) average-case membership testing?",
        options=("list", "set", "tuple", "deque"),
        correct_option="set",
        points=10,
    ),
    AssessmentQuestion(
        domain="python",
        difficulty="MEDIUM",
        prompt="What is the primary purpose of Python's `contextvars` module in async web services?",
        options=(
            "Thread-safe and asyncio-task-local context isolation",
            "Compiling Python bytecode to C",
            "Managing SQLite connection pools",
            "Replacing garbage collection",
        ),
        correct_option="Thread-safe and asyncio-task-local context isolation",
        points=15,
    ),
    AssessmentQuestion(
        domain="python",
        difficulty="HARD",
        prompt="Explain how Python's Global Interpreter Lock (GIL) impacts CPU-bound vs I/O-bound workloads and how to scale CPU-bound tasks.",
        question_type="keyword_rubric",
        rubric_keywords=("multiprocessing", "thread", "i/o", "cpu", "process"),
        points=25,
        estimated_minutes=6,
    ),
    AssessmentQuestion(
        domain="sql",
        difficulty="EASY",
        prompt="Which SQL clause filters grouped rows after aggregation?",
        options=("WHERE", "HAVING", "ORDER BY", "DISTINCT"),
        correct_option="HAVING",
        points=10,
    ),
    AssessmentQuestion(
        domain="sql",
        difficulty="MEDIUM",
        prompt="When designing a composite B-tree index (tenant_id, created_at), which query benefits most?",
        options=(
            "WHERE tenant_id = ? AND created_at >= ?",
            "WHERE created_at >= ? only",
            "ORDER BY random()",
            "Full-text LIKE '%abc%'",
        ),
        correct_option="WHERE tenant_id = ? AND created_at >= ?",
        points=15,
    ),
    AssessmentQuestion(
        domain="system_design",
        difficulty="MEDIUM",
        prompt="Which pattern prevents cascading failures when a downstream webhook endpoint becomes unresponsive?",
        options=("Circuit Breaker", "Singleton", "Factory Method", "Observer"),
        correct_option="Circuit Breaker",
        points=15,
    ),
    AssessmentQuestion(
        domain="system_design",
        difficulty="HARD",
        prompt="Design a rate limiter for a multi-tenant API. Mention algorithms, state storage, and distributed consistency trade-offs.",
        question_type="keyword_rubric",
        rubric_keywords=("token bucket", "sliding window", "redis", "latency", "quota"),
        points=25,
        estimated_minutes=8,
    ),
    AssessmentQuestion(
        domain="security",
        difficulty="MEDIUM",
        prompt="Why should API keys and passwords be compared with `hmac.compare_digest`?",
        options=(
            "To prevent timing side-channel attacks",
            "To compress the hash",
            "To encrypt the payload with AES",
            "To bypass UTF-8 encoding",
        ),
        correct_option="To prevent timing side-channel attacks",
        points=15,
    ),
    AssessmentQuestion(
        domain="cloud_devops",
        difficulty="MEDIUM",
        prompt="In Kubernetes, which probe determines whether a Pod should receive Service traffic?",
        options=("readinessProbe", "livenessProbe", "startupProbe", "initContainer"),
        correct_option="readinessProbe",
        points=15,
    ),
    AssessmentQuestion(
        domain="data_ai",
        difficulty="MEDIUM",
        prompt="Why does Okapi BM25 apply term-frequency saturation compared to raw TF?",
        options=(
            "To prevent repeated occurrences of a single keyword from dominating relevance",
            "To remove all stopwords",
            "To convert text to RGB images",
            "To sort alphabetically",
        ),
        correct_option="To prevent repeated occurrences of a single keyword from dominating relevance",
        points=15,
    ),
)


class QuestionBankService:
    """Manages assessment questions and builds balanced skill-targeted test sets."""

    def __init__(self, initial: tuple[AssessmentQuestion, ...] = _DEFAULT_QUESTIONS) -> None:
        self._questions: dict[str, AssessmentQuestion] = {q.id: q for q in initial}

    def add_question(self, question: AssessmentQuestion) -> AssessmentQuestion:
        """Add a custom question to the bank."""
        self._questions[question.id] = question
        return question

    def list_by_domain(self, domain: str, *, difficulty: str | None = None) -> list[AssessmentQuestion]:
        """Filter questions by domain and optional difficulty."""
        dom = domain.strip().lower()
        items = [q for q in self._questions.values() if q.domain.lower() == dom]
        if difficulty:
            diff = difficulty.strip().upper()
            items = [q for q in items if q.difficulty == diff]
        return items

    def build_assessment_set(
        self,
        domains: tuple[str, ...],
        *,
        max_questions: int = 8,
    ) -> list[AssessmentQuestion]:
        """Assemble a balanced question set across requested domains."""
        selected: list[AssessmentQuestion] = []
        norm_domains = {d.strip().lower() for d in domains}
        for q in self._questions.values():
            if q.domain.lower() in norm_domains:
                selected.append(q)
                if len(selected) >= max_questions:
                    break
        return selected
