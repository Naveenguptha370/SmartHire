# Deployment Guide

## Production Build

```bash
npm install
npm run build
```

## Backend Deployment
1. Set `NODE_ENV=production`, a strong `JWT_SECRET`, and `CORS_ORIGIN` pointing to your frontend URL.
2. Run Prisma migrations: `npx prisma migrate deploy` inside `apps/api`.
3. Start the compiled API server: `npm run start -w apps/api`.

## Frontend Deployment
Deploy `apps/web/dist` to Vercel, Netlify, or any static host with `VITE_API_URL` configured to your backend `/api` URL.
