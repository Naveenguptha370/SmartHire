# Contributing to SmartHire

Thank you for contributing to SmartHire!

## Branching & Pull Requests

1. Create a focused branch from `main` using a descriptive prefix (`feat/`, `fix/`, `docs/`, `test/`, `chore/`).
2. Keep commits small, focused, and written using **Conventional Commits**:
   - `feat(auth): implement JWT authentication`
   - `feat(jobs): add job search and filtering`
   - `feat(resume): implement PDF resume extraction`
   - `feat(ai): add resume matching algorithm`
   - `fix(applications): prevent duplicate applications`
   - `test(auth): add authentication integration tests`
   - `docs(api): document job endpoints`
3. Fill out the PR template completely.
4. Ensure `npm run test` and `npm run build` pass before requesting review.

## Code Quality

- Never commit `.env` files, secrets, uploaded user resumes, or SQLite `.db` files.
- Always validate inputs with Zod on the backend and handle errors centrally.
- Never expose `passwordHash` in any API response.
