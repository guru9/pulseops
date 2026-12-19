# CI/CD & Versioning (`v0.1.1`)

## GitHub Actions Stages (`.github/workflows/ci.yml`)
Triggered on `push` (`main`, `feat/**`, `v*` tags) and `pull_request` (`main`):

1. **`1a. Lint (Backend)`**: Runs `ruff check .` on `backend/`.
2. **`1b. Lint (Frontend)`**: Runs `npx tsc --noEmit` on `frontend/`.
3. **`2. Security Audit`**: Runs `npm audit --audit-level=high` on `frontend/`.
4. **`3. Test & HTML Report`** *(after `1a`)*: Runs `pytest -v --html=reports/test_report.html --self-contained-html` and uploads `pytest-html-report`.
5. **`4a. Build (Backend)`** *(after `3`)*: Runs `python -m build` and uploads `backend-dist`.
6. **`4b. Build (Frontend)`** *(after `1b`)*: Runs `npm ci && npm run build` and uploads `frontend-dist`.
7. **`5. Publish Release (Tags)`** *(after `3`, `4a`, `4b`)*: On `v*` tags, creates a GitHub Release with auto-generated release notes.

## Release Tagging
```bash
git tag -a v0.1.1 -m "PulseOps v0.1.1"
git push origin main
git push origin --tags
```
