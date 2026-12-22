# SmartHire REST API Reference

Base URL: `http://localhost:5000/api`

All protected endpoints require header:
```http
Authorization: Bearer <jwt_token>
```

## Health
- `GET /health` — Service health check.

## Auth (`/api/auth`)
- `POST /register/candidate` — Register a job seeker account.
- `POST /register/recruiter` — Register a recruiter and company account.
- `POST /login` — Authenticate and receive a JWT access token.
- `POST /logout` — Logout (auth required).
- `GET /me` — Current authenticated user profile.
- `PUT /change-password` — Update password.

## Jobs (`/api/jobs`)
- `GET /` — Search, filter, sort, and paginate published jobs.
- `GET /:id` — Job details and company info (records view).
- `GET /recruiter/mine` — List authenticated recruiter's jobs.
- `POST /` — Create job posting (`RECRUITER`).
- `PUT /:id` — Update job posting (`RECRUITER` owner / `ADMIN`).
- `DELETE /:id` — Delete job posting (`RECRUITER` owner / `ADMIN`).

## Resumes (`/api/resumes`)
- `POST /upload` — Upload PDF/DOCX/TXT resume (`multipart/form-data`, field `resume`).
- `GET /mine` — List candidate's uploaded resumes.
- `PATCH /:id/primary` — Set primary resume.
- `DELETE /:id` — Delete resume and stored file.
- `GET /:id` — Authorized resume view (owner, recruiter of applicant, or admin).

## Matching (`/api/matching`)
- `GET /job/:jobId` — Calculate match breakdown for current candidate.
- `GET /recommendations` — Top recommended jobs sorted by match score.
- `POST /analyze-job` — Auto-extract skills from a job description.

## Applications (`/api/applications`)
- `POST /` — Apply for a job (prevents duplicates).
- `GET /mine` — List candidate applications.
- `PATCH /:id/withdraw` — Withdraw application.
- `GET /recruiter` — List applicants for recruiter's jobs.
- `PATCH /:id/status` — Update application status & notes.

## Interviews (`/api/interviews`)
- `GET /` — List interviews for current candidate or recruiter.
- `POST /` — Schedule online or offline interview.
- `PUT /:id` — Update status, schedule, feedback, or rating.

## Notifications (`/api/notifications`) & Saved Jobs (`/api/saved-jobs`)
- `GET /notifications` — List notifications and unread count.
- `PATCH /notifications/:id/read` — Mark notification read.
- `PATCH /notifications/read-all` — Mark all read.
- `GET /saved-jobs` — List saved jobs.
- `POST /saved-jobs/:jobId` — Save a job.
- `DELETE /saved-jobs/:jobId` — Unsave a job.

## Admin (`/api/admin`)
- `GET /analytics` — Platform metrics, breakdowns & audit logs.
- `GET /users` — List/search users by role.
- `PATCH /users/:id` — Suspend/reactivate or change role.
- `GET /jobs` — List all jobs for moderation.
- `PATCH /jobs/:id/moderate` — Approve, close, or flag a job.
- `GET /applications` — List recent platform applications.
