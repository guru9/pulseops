# Step 1: Infrastructure & Database (`feat/step-1-infra-db`)
- Create `docker-compose.yml` (`postgres:17-alpine`, `redis:7-alpine`, `backend`, `worker`, `frontend`).
- Initialize `backend/` with `pyproject.toml` (FastAPI, Pydantic v2, psycopg, redis, pytest, pytest-html, httpx, ruff).
- Create PostgreSQL schema (`devices`, `events`, `rules`, `incidents`, `rule_evaluations`).
- Add `/health` and `/ready` endpoints.
