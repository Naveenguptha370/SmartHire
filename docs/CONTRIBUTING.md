# Contributing to SmartHire

Thank you for contributing to SmartHire!

## Branch & Commit Workflow
1. Create a feature branch from `main`: `git checkout -b feat/<scope>` or `fix/<scope>`.
2. Keep each commit focused and use **Conventional Commits**:
   - `feat(scope): add new capability`
   - `fix(scope): resolve bug or edge case`
   - `test(scope): add unit or integration tests`
   - `docs(scope): update documentation`
   - `perf(scope): improve performance`
   - `chore(scope): tooling or config changes`
3. Run checks before opening a PR:
   ```bash
   npm run build
   npm test
   ```
4. Open a Pull Request using `.github/pull_request_template.md`.
5. Never commit `.env` files, secrets, SQLite database files, or uploaded user resumes.
