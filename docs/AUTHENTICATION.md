# Authentication & Authorization Guide

SmartHire uses **stateless JWT access tokens** combined with **bcrypt password hashing** (10 salt rounds) and strict **Role-Based Access Control (RBAC)**.

## Roles
- `CANDIDATE` — Manage own profile, upload resumes, compute match scores, save jobs, apply, track applications, withdraw.
- `RECRUITER` — Manage own company profile, CRUD own job postings, review applicants for own jobs, schedule/update interviews.
- `ADMIN` — Platform analytics, user suspension/reactivation, job moderation, audit logs.

## Flows
1. **Registration:** `POST /api/auth/register/candidate` or `POST /api/auth/register/recruiter`.
   - Passwords validated by Zod (8+ characters, at least one letter and one number).
   - `passwordHash` is stripped from all API responses via `sanitizeUser()`.
2. **Login:** `POST /api/auth/login` verifies password hash and returns `{ token, user }`.
3. **Authenticated Requests:** Pass `Authorization: Bearer <token>`.
4. **Suspension Check:** Suspended users are blocked immediately in `authenticate` middleware (`403 Forbidden`).
5. **Rate Limiting:** Auth endpoints are protected by `authRateLimiter` (40 requests / 15 minutes outside test mode).
