# SmartHire Enterprise Python Platform — Architecture

## Overview

`smarthire_enterprise` is the Python 3.12 enterprise recruitment, ATS, resume intelligence, analytics, compliance, and API platform built alongside the existing TypeScript/React SmartHire monorepo (`backend/` + `frontend/`).

## Layered Architecture

```
smarthire_enterprise/
├── core/                  # Settings, structured exceptions, value objects, PII-masking JSON logger
├── models/                # Pydantic v2 domain models (User, Candidate, Job, Interview, ATS)
├── db/                    # SQLAlchemy 2.0 ORM, repositories, TTL+LRU cache, inverted index, seeder
├── services/
│   ├── candidate/         # Skill taxonomy, career timeline, deduplication, talent pools, workflow, CSV/JSON IO
│   ├── parsing/           # Multi-format extractors (PDF/DOCX/HTML/TXT), segmenter, NER, ATS quality
│   ├── matching/          # Okapi BM25, TF-IDF cosine, multi-factor scorer, explainer, recommender
│   ├── jobs/              # Requisitions, templates, JD bias linter, salary benchmarker, syndication, dashboard
│   ├── interviews/        # Slot intersection scheduler, load balancer, .ics generator, rubrics, scorecards, calibration
│   ├── ats/               # Pipeline engine, automation rules, screening, SLA monitor, offers, comms, rediscovery
│   ├── analytics/         # Funnel, velocity (P50/P90), sourcing ROI, recruiter metrics, EEO 4/5ths, forecast, reports
│   ├── security/          # Password policy/bcrypt, JWT HS256 rotation, RBAC/ABAC, API keys, rate limiters, sanitizer, GDPR, SHA-256 audit chain
│   ├── enterprise/        # Multi-tenancy, feature flags, quotas, signed webhooks, retention, moderation, health/circuit-breaker, admin console
│   ├── assessments/       # Multi-domain question bank & timed MCQ/rubric auto-grader
│   ├── onboarding/        # Background verification & Day-1 onboarding checklist
│   ├── notifications/     # Deduplicated multi-channel dispatcher & Markdown/HTML digests
│   └── compliance/        # SOC2/ISO27001 automated control checks & AEDT bias audit
├── api/                   # FastAPI application factory, middleware, auth dependencies, v2 routers
├── sdk/                   # Typed SmartHireClient Python HTTP SDK
├── cli/                   # Click CLI (`smarthire-cli`)
└── benchmarks/            # Deterministic throughput & latency benchmark suite
```

## Key Design Principles

- **Zero Paid External APIs:** All resume parsing (PyMuPDF, python-docx, BeautifulSoup), NLP entity extraction, Okapi BM25 + TF-IDF matching (scikit-learn), and EEO/SOC2 analytics run 100% locally.
- **Tamper-Evident Security:** SHA-256 hash-chained audit logs, bcrypt password hashing, HS256 JWT refresh rotation with replay detection, RBAC/ABAC tenant isolation, and GDPR Article 17/20 support.
- **Observability & Resilience:** Correlation-ID propagation, PII-masking structured logs, circuit breakers, and subsystem health probes.
