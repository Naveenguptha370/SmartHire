# Deployment Guide

## Option 1: Docker Compose (Recommended)
```bash
docker compose up --build -d
```
- Frontend (Nginx): `http://localhost:5173`
- Backend API: `http://localhost:5000/api`
- SQLite DB and uploaded resumes persist via mounted Docker volumes.

## Option 2: Manual Production Build
```bash
# Backend
cd backend
npm ci
npx prisma generate
npx prisma migrate deploy
npm run build
npm start

# Frontend
cd ../frontend
npm ci
npm run build
# Serve frontend/dist via Nginx, Caddy, Vercel, or Netlify
```

## Required Production Environment Variables
- `NODE_ENV=production`
- `JWT_SECRET` — Strong random secret (32+ chars)
- `DATABASE_URL=file:./dev.db`
- `CORS_ORIGIN` — Exact deployed frontend origin(s)
- `AI_PROVIDER=local` (or `openai` / `gemini` with respective API key)
