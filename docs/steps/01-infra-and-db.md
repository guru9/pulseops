# Step 1: Infrastructure & Database (`feat/step-1-infra-db`)

## What Was Built
- `docker-compose.yml`: `postgres:17-alpine`, `redis:7-alpine`, and `backend` with healthchecks.
- `backend/pyproject.toml`: FastAPI, Pydantic v2, psycopg, redis, pytest, pytest-html, httpx, ruff.
- `backend/app/db/schema.sql`: `devices`, `events`, `rules`, `incidents` (with partial unique index `idx_active_incident`), and `rule_evaluations`.
- `backend/app/main.py`: `/health` and `/ready` endpoints.

## Setup Option A: With Docker (Recommended for Evaluators)
```bash
docker compose up --build
```

## Setup Option B: Local macOS Without Docker (Homebrew)
```bash
# 1. Install & start PostgreSQL 17 and Redis
brew install postgresql@17 redis
brew services start postgresql@17
brew services start redis

# 2. Create user, database, and load schema
/opt/homebrew/opt/postgresql@17/bin/psql postgres -c "CREATE USER pulseops WITH PASSWORD 'pulseops_secret';"
/opt/homebrew/opt/postgresql@17/bin/createdb -O pulseops pulseops
/opt/homebrew/opt/postgresql@17/bin/psql -U pulseops -d pulseops -f backend/app/db/schema.sql
```
