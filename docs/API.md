# REST API Reference

Base URL: `http://localhost:5000/api`

All responses follow a consistent envelope:
```json
{ "success": true, "message": "OK", "data": {} }
```

## Health
- `GET /api/health`

## Authentication
- `POST /api/auth/register` — Register Candidate or Recruiter
- `POST /api/auth/login` — Login and receive JWT access token
- `GET /api/auth/me` — Current authenticated user profile
- `POST /api/auth/logout` — Log out and record audit entry

## Profiles & Companies
- `GET /api/profile/candidate` / `PUT /api/profile/candidate`
- `GET /api/profile/recruiter` / `PUT /api/profile/recruiter`
- `GET /api/companies` / `GET /api/companies/:id`
- `GET /api/companies/mine` / `POST /api/companies/mine`

## Jobs
- `GET /api/jobs` — Search, filter (`location`, `employmentType`, `skill`, `salaryMin`, `experienceMax`), sort (`newest`, `relevance`, `views`), paginate
- `GET /api/jobs/:id` — Details + match breakdown for signed-in candidate
- `POST /api/jobs` — Create job (Recruiter)
- `PUT /api/jobs/:id` — Update job (Owner Recruiter or Admin)
- `DELETE /api/jobs/:id` — Delete job (Owner Recruiter or Admin)
- `POST /api/jobs/:id/save` — Toggle saved job (Candidate)
- `GET /api/jobs/saved/list` — List saved jobs (Candidate)
- `GET /api/jobs/recommendations/me` — Top ranked recommendations (Candidate)
- `GET /api/jobs/recruiter/mine` — Recruiter's own jobs

## Resumes & Matching
- `GET /api/resumes`
- `POST /api/resumes/upload` (multipart/form-data field `file`)
- `PATCH /api/resumes/:id/primary`
- `DELETE /api/resumes/:id`
- `POST /api/resumes/match/:jobId`

## Applications
- `POST /api/applications/jobs/:jobId/apply`
- `GET /api/applications/me`
- `PATCH /api/applications/:id/withdraw`
- `GET /api/applications/recruiter`
- `PATCH /api/applications/:id/status`

## Interviews
- `GET /api/interviews`
- `POST /api/interviews`
- `PATCH /api/interviews/:id`

## Notifications
- `GET /api/notifications`
- `PATCH /api/notifications/read-all`
- `PATCH /api/notifications/:id/read`

## Analytics & Admin
- `GET /api/analytics/candidate`
- `GET /api/analytics/recruiter`
- `GET /api/analytics/admin`
- `GET /api/analytics/admin/users`
- `PATCH /api/analytics/admin/users/:id/status`
- `GET /api/analytics/admin/jobs`
