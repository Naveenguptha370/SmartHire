# Testing Guide

SmartHire uses **Vitest** and **Supertest** with an isolated SQLite test database (`backend/prisma/test.db`).

## Running Tests
```bash
# Run all unit and integration tests once
npm test

# Watch mode during development
npm --prefix backend run test:watch
```

## Test Structure
- `backend/tests/setup.ts` — Resets `prisma/test.db` before running tests so development data (`dev.db`) is never modified.
- `backend/tests/unit/password.test.ts` — Bcrypt hashing and verification.
- `backend/tests/unit/matching.test.ts` — Skill extraction and deterministic scoring engine.
- `backend/tests/unit/resumeParser.test.ts` — Text cleaning and resume parsing utilities.
- `backend/tests/integration/api.test.ts` — End-to-end API coverage (health, registration, login, RBAC, job CRUD, search, match scoring, applications, duplicate prevention, interviews, notifications, admin analytics).
- `backend/tests/integration/database.test.ts` — Relational constraints, uniqueness, and cascade behavior.
