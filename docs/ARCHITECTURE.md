# SmartHire Architecture

SmartHire follows a clean, modular full-stack architecture with clear separation of concerns.

## Backend Structure (`backend/src`)
- `config/` — Environment parsing and defaults (`env.ts`).
- `database/` — Shared Prisma Client singleton (`prisma.ts`).
- `middleware/` — JWT authentication, RBAC authorization, Zod validation, Multer file upload validation, rate limiting, and centralized error handling.
- `validators/` — Request schema definitions using Zod.
- `services/` — Business logic isolated from HTTP transport (auth, profiles, companies, jobs, resumes, parser, matching engine, applications, interviews, notifications, saved jobs, admin).
- `controllers/` — Thin Express handlers translating HTTP requests/responses.
- `routes/` — RESTful route definitions mounted under `/api`.
- `utils/` — API errors, standardized responses, JWT, bcrypt, logger, sanitization, and skill catalog.

## Database Schema (SQLite via Prisma)
15 relational models: `User`, `CandidateProfile`, `RecruiterProfile`, `Company`, `Job`, `JobSkill`, `Resume`, `Application`, `SavedJob`, `Interview`, `Notification`, `Skill`, `ResumeSkill`, `JobView`, `AuditLog`.

## AI Matching Engine
Weighted deterministic compatibility scoring (default `local` provider):
- **Skills Match (55%):** Overlap between extracted/declared candidate skills and required job skills.
- **Experience Match (25%):** Comparison against minimum/maximum experience requirements.
- **Keyword Overlap (20%):** Normalized domain keyword overlap between resume text and job description.

External providers (`openai`, `gemini`) plug into the same `MatchingProvider` interface and gracefully fall back to the local matcher whenever no API key is configured.
