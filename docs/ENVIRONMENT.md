# Environment Configuration

Copy `apps/api/.env.example` to `apps/api/.env`.

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `5000` | API server port |
| `NODE_ENV` | `development` | `development`, `test`, or `production` |
| `CORS_ORIGIN` | `http://localhost:5173` | Comma-separated allowed origins |
| `DATABASE_URL` | `file:./dev.db` | SQLite database file path |
| `JWT_SECRET` | — | Secret key used to sign JWT tokens |
| `JWT_EXPIRES_IN` | `7d` | Access token expiration |
| `AI_PROVIDER` | `local` | `local` (deterministic fallback) or `openai` |
| `UPLOAD_DIR` | `./uploads` | Local directory for uploaded resumes |
| `MAX_FILE_SIZE_MB` | `5` | Maximum resume upload size in MB |
