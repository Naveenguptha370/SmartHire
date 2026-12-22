# Testing Guide

SmartHire uses **Vitest** and **Supertest** with an isolated SQLite database (`apps/api/prisma/test.db`).

```bash
npm run test
```

## Coverage Areas
- Resume skill & experience extraction unit tests
- AI matching compatibility scoring & deterministic fallback verification
- Auth registration, duplicate prevention, and login
- RBAC enforcement (candidates blocked from recruiter/admin routes)
- Job creation, search, application workflow, duplicate prevention, shortlisting, interview scheduling, and notifications
