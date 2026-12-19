# CI/CD & Versioning (`v0.1.0`)

## GitHub Actions Stages (`.github/workflows/ci.yml`)
Triggered on `push` (`main`, `feat/**`, `v*` tags) and `pull_request` (`main`):

1. **Lint (`lint`)**: Runs `ruff check .` on `backend/`.
2. **Security Audit (`audit`)**: Runs `npm audit --audit-level=high` on `frontend/`.
3. **Test & Report (`test`)**: Runs `pytest -v --html=reports/test_report.html --self-contained-html` and uploads `pytest-html-report`.
4. **Build (`build`)**: Runs `npm ci && npm run build` on `frontend/` and uploads `frontend-dist`.
5. **Publish (`publish`)**: On `v*` tags, creates a GitHub Release with auto-generated release notes.

## Release Tagging
```bash
git tag -a v0.1.1 -m "PulseOps v0.1.1"
git push origin main
git push origin --tags
```
