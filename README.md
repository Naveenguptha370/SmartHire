# SmartHire — AI-Powered Job Portal

SmartHire is a full-stack recruitment and talent-matching web application connecting **Job Seekers (Candidates)**, **Recruiters**, and **Administrators**. It features automated PDF/DOCX resume parsing, transparent skill-compatibility scoring (with a deterministic local fallback engine requiring no external API key), role-based dashboards, interview scheduling, real-time notifications, and platform analytics.

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React 19, Vite, TypeScript, Tailwind CSS, React Router, Axios, Lucide React, Recharts, React Hook Form, Zod |
| **Backend** | Node.js, Express.js, TypeScript, JWT Authentication, bcryptjs, Zod, Helmet, CORS, Express Rate Limit, Multer |
| **Database** | SQLite with Prisma ORM (15 normalized models, migrations & seed script) |
| **AI / Parsing** | `pdf-parse`, `mammoth`, configurable provider interface (`local` / `openai` / `gemini`) with deterministic local fallback |
| **Testing** | Vitest & Supertest with isolated `test.db` SQLite database |

## Quick Start

### 1. Install Dependencies
```bash
npm run install:all
```

### 2. Configure Environment
```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

### 3. Initialize & Seed SQLite Database
```bash
npm --prefix backend run db:generate
npm --prefix backend run db:migrate
npm --prefix backend run db:seed
```

### 4. Run Locally (Backend + Frontend)
```bash
npm run dev
```
- **Frontend:** `http://localhost:5173`
- **Backend API:** `http://localhost:5000/api`
- **Health Check:** `http://localhost:5000/api/health`

## Demo Accounts (Seeded)

| Role | Email | Password |
| --- | --- | --- |
| **Admin** | `admin@smarthire.dev` | `Admin@123` |
| **Recruiter** | `recruiter@technova.dev` | `Recruiter@123` |
| **Recruiter** | `recruiter@cloudscale.dev` | `Recruiter@123` |
| **Candidate** | `alex@candidate.dev` | `Candidate@123` |
| **Candidate** | `priya@candidate.dev` | `Candidate@123` |
| **Candidate** | `marcus@candidate.dev` | `Candidate@123` |

## Testing & Builds

```bash
# Run unit and API integration tests (uses isolated prisma/test.db)
npm test

# Build backend & frontend for production
npm run build
```

## Documentation

- [Architecture Overview](docs/ARCHITECTURE.md)
- [REST API Reference](docs/API.md)
- [GitHub Contribution Roadmap (110 PRs / 105 Commits)](docs/ROADMAP.md)
- [PR Template](.github/pull_request_template.md)

## Key Features

- **Public Portal:** Landing page, job search with multi-filter pagination (location, type, salary, skills, sorting), job detail view, authentication.
- **Candidate Portal:** Dashboard stats & completion bar, profile editor, PDF/DOCX/TXT resume upload & skill extraction, transparent match score breakdown, application timeline & withdrawal, saved jobs, notifications.
- **Recruiter Portal:** Analytics dashboard with Recharts bar/pie charts, full job CRUD with auto-skill extraction, applicant management sorted by match score, resume viewer, online/offline interview scheduling & feedback.
- **Admin Portal:** Platform analytics, user suspension/reactivation, job moderation queue, audit logs.


---

## SmartHire Enterprise Python Platform (`smarthire_enterprise/`)

In addition to the TypeScript/React portal, SmartHire includes a full-featured **Python 3.12 Enterprise Platform** (`smarthire_enterprise/`) powered by **FastAPI**, **Pydantic v2**, **SQLAlchemy 2.0**, **scikit-learn**, **PyMuPDF**, **python-docx**, **PyJWT**, **bcrypt**, and **pytest**:

- **Candidate & Resume Intelligence:** Skill taxonomy, career timeline overlap/gap analysis, fuzzy deduplication, talent pools, CSV/JSON bulk I/O, PDF/DOCX/HTML text extraction, section segmentation, entity extraction, and ATS quality scoring.
- **Intelligent Matching:** Okapi BM25 + TF-IDF cosine hybrid ranking, multi-factor compatibility scoring, explainable skill-gap reports, and diversity-aware bidirectional recommendations.
- **Jobs, Interviews & ATS:** Requisition approvals, JD bias/inclusivity linter, market salary benchmarking, RSS/JSON/Schema.org syndication, multi-party slot intersection scheduler, `.ics` invites, rubrics, blind scorecards, calibration, automated ATS rules, SLA bottleneck monitor, offers, and silver-medalist rediscovery.
- **Enterprise, Security & Compliance:** Multi-tenancy, feature flags, plan quotas, HMAC-SHA256 webhooks, data retention with legal holds, spam/scam job moderation, RBAC/ABAC, JWT refresh rotation, API keys, rate limiters, GDPR export/erasure, SHA-256 tamper-evident audit chain, SOC2/ISO27001 checks, and AEDT bias audits.
- **API, SDK & CLI:** FastAPI v2 REST API (`/api/v2/*`), typed `SmartHireClient` SDK, and Click CLI (`smarthire-cli`).

### Run Python Enterprise API & Tests

```bash
cd smarthire_enterprise
pip install -e ".[dev]"
pytest
uvicorn smarthire_enterprise.api.app:create_app --factory --host 0.0.0.0 --port 8000
```

### Enterprise Documentation
- [Python Enterprise Architecture](docs/PYTHON_ENTERPRISE_ARCHITECTURE.md)
- [Python v2 REST API Reference](docs/PYTHON_API_REFERENCE.md)
- [Development Progress Report](DEVELOPMENT_PROGRESS.md)
