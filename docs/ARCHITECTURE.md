# Architecture Overview

SmartHire uses a TypeScript monorepo (`npm workspaces`) with two applications:

- **`apps/web`** — React 18 + Vite + Tailwind CSS v4 SPA communicating with the REST API over Axios.
- **`apps/api`** — Express.js + Prisma ORM + SQLite backend organized into modular layers (`routes`, `services`, `middleware`, `validators`, `database`, `utils`, `types`).

## Key Architectural Decisions

1. **SQLite-Only Persistence:** Prisma manages all 15 relational models, migrations, indexes, unique constraints, and cascading deletes on SQLite.
2. **Configurable AI Provider Interface:** `AIProvider` abstracts resume-to-job matching. By default, `LocalDeterministicAIProvider` (`local-deterministic-v1`) runs transparently with zero external API keys:
   - 55% weighted skill compatibility
   - 20% experience alignment
   - 15% keyword relevance
   - 10% requirements coverage
3. **Security First:** Helmet headers, CORS allowlist, rate limiting, bcryptjs hashing, JWT Bearer auth, Zod validation, Multer file type/size enforcement, ownership checks on every resource mutation, and sanitized user payloads.
