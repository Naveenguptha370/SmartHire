# SmartHire – AI-Powered Job Portal

SmartHire is a full-stack recruitment platform connecting **Candidates**, **Recruiters**, and **Administrators**. It features a transparent, configurable AI matching engine (with a deterministic local fallback that requires no external API key), PDF/DOCX/TXT resume parsing, role-based dashboards, interview scheduling, notifications, analytics, and automated tests.

## Tech Stack

- **Frontend:** React 18, Vite, TypeScript, Tailwind CSS v4, React Router v7, Axios, Lucide React, Recharts, React Hook Form, Zod
- **Backend:** Node.js, Express.js, TypeScript, REST APIs, JWT Authentication, bcryptjs, Zod, Multer, Helmet, Rate Limiting
- **Database:** SQLite + Prisma ORM (15 relational models with migrations & seed data)
- **AI / Resume Parsing:** `pdf-parse`, `mammoth`, configurable `AIProvider` interface + `local-deterministic-v1` fallback
- **Testing:** Vitest + Supertest with isolated `test.db`

## Features

- **Public:** Landing page, job search & multi-filter board, pagination, job details, registration, login
- **Candidate:** Dashboard with Recharts pipeline chart, profile completion tracker, resume upload & skill extraction, interactive match analysis, job applications with timeline, saved jobs, withdrawal, notifications
- **Recruiter:** Dashboard with job performance analytics, company profile settings, full job CRUD (publish/close/delete), applicant review ranked by match score, shortlist/hire/reject, interview scheduling (online/phone/in-person)
- **Admin:** Platform analytics (users by role, jobs by type), user management (suspend/restore), audit logs

## Demo Accounts

All seeded accounts share the password: **`Password123!`**

| Role | Email |
|------|-------|
| Admin | `admin@smarthire.dev` |
| Recruiter | `recruiter@smarthire.dev` |
| Candidate | `candidate@smarthire.dev` |

## Quick Start

```bash
# 1. Install dependencies
npm install

# 2. Configure API environment
cp apps/api/.env.example apps/api/.env

# 3. Generate Prisma client, migrate SQLite DB, and seed demo data
npm run db:generate
npm run db:migrate
npm run db:seed

# 4. Start both API (http://localhost:5000) and Web (http://localhost:5173)
npm run dev
```

## Scripts

| Command | Description |
|---------|-------------|
| `npm run dev` | Run backend & frontend concurrently |
| `npm run build` | Compile TypeScript API & build Vite Web app |
| `npm run test` | Run Vitest + Supertest suite on isolated `test.db` |
| `npm run typecheck` | Type-check both workspaces |
| `npm run db:migrate` | Run Prisma migrations on SQLite |
| `npm run db:seed` | Seed realistic demo data |

## Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [Environment Configuration](docs/ENVIRONMENT.md)
- [Architecture Overview](docs/ARCHITECTURE.md)
- [Database Schema (15 SQLite Models)](docs/DATABASE.md)
- [REST API Reference](docs/API.md)
- [Authentication & RBAC](docs/AUTHENTICATION.md)
- [Testing Guide](docs/TESTING.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [GitHub Development Roadmap](docs/ROADMAP.md)
- [Contributing Guidelines](CONTRIBUTING.md)

## Screenshots

- *Landing Page:* `docs/screenshots/landing.png` (placeholder)
- *Candidate Dashboard:* `docs/screenshots/candidate-dashboard.png` (placeholder)
- *Recruiter Dashboard:* `docs/screenshots/recruiter-dashboard.png` (placeholder)
- *Admin Analytics:* `docs/screenshots/admin-dashboard.png` (placeholder)

## License

MIT
