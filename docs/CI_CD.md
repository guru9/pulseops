# CI/CD & Versioning (`v0.1.0`)

## GitHub Actions (`.github/workflows/ci.yml`)
Triggered on every push to `main` or `feat/**` and on pull requests to `main`:
1. **`backend-ci`**: Installs Python `3.13` + `.[dev]`, runs `ruff check .`, runs `pytest -v --html=reports/test_report.html --self-contained-html`, and uploads `pytest-html-report` as a workflow artifact.
2. **`frontend-ci`**: Installs Node `24`, runs `npm ci`, and verifies `npm run build` for the Angular dashboard.

## Release Tagging
```bash
git tag -a v0.1.0 -m "PulseOps v0.1.0"
git push -u origin --all --tags
```
