# Installation Guide

## Prerequisites
- Node.js 20+ (tested on Node 24)
- npm 10+

## Setup Steps

```bash
git clone https://github.com/Naveenguptha370/SmartHire.git
cd SmartHire
npm install
cp apps/api/.env.example apps/api/.env
npm run db:generate
npm run db:migrate
npm run db:seed
npm run dev
```

- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:5000/api`
