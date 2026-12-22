# Database Schema (SQLite + Prisma)

SmartHire defines **15 relational models** in `apps/api/prisma/schema.prisma`:

1. `User` — Accounts with role (`CANDIDATE`, `RECRUITER`, `ADMIN`), status flags, and timestamps.
2. `CandidateProfile` — 1:1 profile for candidates (headline, bio, location, experience, salary, links, skillsText).
3. `RecruiterProfile` — 1:1 profile for recruiters linked to a `Company`.
4. `Company` — Organization profile with unique `slug`, industry, size, and website.
5. `Job` — Job postings with salary range, experience range, employment type, status, deadline, and view counter.
6. `Skill` — Normalized catalog of technical and soft skills.
7. `JobSkill` — Join table linking `Job` and `Skill` with `isRequired` and `weight`.
8. `Resume` — Uploaded PDF/DOCX/TXT resume metadata, extracted text, experience years, and `isPrimary` flag.
9. `ResumeSkill` — Extracted skills linked to a `Resume` with confidence score.
10. `Application` — Candidate applications with unique `(jobId, candidateId)` constraint, status, match score, and breakdown JSON.
11. `SavedJob` — Candidate bookmarks with unique `(userId, jobId)` constraint.
12. `Interview` — Online/in-person/phone interview schedule, link, status, and feedback.
13. `Notification` — Read/unread user notifications triggered on application, status, and interview events.
14. `JobView` — Audit/analytics view records for job postings.
15. `AuditLog` — Platform audit trail for auth, seeding, and admin actions.
