# SmartHire Enterprise v2 REST API Reference

Base URL: `http://localhost:8000` (FastAPI + OpenAPI at `/docs`)

## System
- `GET /api/v2/health` — Subsystem health probes & latency diagnostics.

## Authentication (`/api/v2/auth`)
- `POST /api/v2/auth/register` — Register user account and issue JWT access/refresh pair.
- `POST /api/v2/auth/login` — Authenticate credentials with brute-force lockout protection.
- `POST /api/v2/auth/refresh` — Rotate refresh token and detect token replay.
- `GET /api/v2/auth/me` — Return authenticated user profile.

## Candidates & Resume Intelligence (`/api/v2/candidates`)
- `POST /api/v2/candidates` — Create candidate profile with skill taxonomy normalization.
- `GET /api/v2/candidates/{id}/completeness` — Compute weighted profile completeness score (0–100).
- `POST /api/v2/candidates/analyze-resume` — Extract entities & ATS quality score from raw resume text.

## Jobs & Matching (`/api/v2/jobs`)
- `POST /api/v2/jobs` — Create draft job posting and index in `InvertedSearchIndex`.
- `POST /api/v2/jobs/{id}/publish` — Publish job with TTL expiration and SEO slug.
- `GET /api/v2/jobs/search?q=...` — Weighted full-text search over indexed jobs.
- `POST /api/v2/jobs/analyze-jd` — Lint JD for inclusivity bias, readability, and skills.
- `GET /api/v2/jobs/{id}/matches` — Explainable candidate-to-job match rankings.

## ATS (`/api/v2/ats`)
- `POST /api/v2/ats/applications` — Submit application with duplicate guard.
- `POST /api/v2/ats/applications/{id}/stage` — Transition application stage with history audit.
- `GET /api/v2/ats/sla-breaches` — Scan active applications for SLA breaches.

## Interviews (`/api/v2/interviews`)
- `POST /api/v2/interviews` — Schedule interview with multi-party conflict detection.
- `GET /api/v2/interviews/{id}/ics` — Download RFC 5545 `.ics` calendar invite.
- `POST /api/v2/interviews/{id}/scorecards` — Submit interviewer scorecard.

## Analytics (`/api/v2/analytics`)
- `GET /api/v2/analytics/executive` — Unified funnel, velocity, and sourcing KPIs.
- `GET /api/v2/analytics/funnel.csv` — Export hiring funnel metrics as CSV.

## Admin & Enterprise (`/api/v2/admin`)
- `GET /api/v2/admin/overview` — Platform overview, audit chain validity, and diagnostics.
- `POST /api/v2/admin/users/{id}/suspend` — Suspend user with audit logging.
- `GET /api/v2/admin/audit-logs` — Query tamper-evident audit chain.
- `POST /api/v2/admin/tenants` — Provision isolated enterprise tenant workspace.
