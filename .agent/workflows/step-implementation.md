# Step Implementation Workflow

1. Create and checkout the step branch (e.g. `git checkout -b feat/step-1-infra-db`).
2. Read the corresponding `docs/steps/<step>.md` and `docs/ARCHITECTURE.md`.
3. Implement the minimal, clean solution for that step.
4. Run `pytest -v --html=reports/test_report.html --self-contained-html` (and `ruff check .` for Python).
5. Commit with a clear message and push the branch to `origin`.
