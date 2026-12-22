# Database Schema Documentation (SQLite + Prisma)

SmartHire uses **SQLite** as its sole relational database, managed with **Prisma ORM** and versioned migrations in `backend/prisma/migrations/`.

## Core Models (15)
1. **User** — Central auth record (`email` unique, `role`, `isActive`, `isSuspended`).
2. **CandidateProfile** — One-to-one with `User` (`experienceYears`, `location`, `skillsSummary`, social links).
3. **RecruiterProfile** — One-to-one with `User`, belongs to `Company`.
4. **Company** — Employer profile (`slug` unique, `industry`, `location`, `verified`).
5. **Skill** — Normalized skill catalog (`name` unique, `category`).
6. **Job** — Job postings with salary range, experience range, `employmentType`, `status`, and `viewsCount`.
7. **JobSkill** — Many-to-many join between `Job` and `Skill` (unique `[jobId, skillId]`).
8. **Resume** — Uploaded resume metadata (`storedName` unique, `extractedText`, `isPrimary`).
9. **ResumeSkill** — Extracted skills mapped from `Resume` to `Skill` with `confidence`.
10. **Application** — Candidate applications (unique `[jobId, candidateId]` prevents duplicates).
11. **SavedJob** — Candidate bookmarks (unique `[candidateId, jobId]`).
12. **Interview** — Online/offline scheduling linked to `Application` with feedback & rating.
13. **Notification** — In-app alerts with `isRead` tracking.
14. **JobView** — View telemetry linked to `Job` and optional `User`.
15. **AuditLog** — Admin moderation and system activity log.

## Common Commands
```bash
npm --prefix backend run db:generate
npm --prefix backend run db:migrate
npm --prefix backend run db:seed
npm --prefix backend run db:studio
```
