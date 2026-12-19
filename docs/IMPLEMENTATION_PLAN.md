# Step-by-Step Implementation Plan

## Phase 1: Infrastructure & Database Foundation
1. Create `docker-compose.yml` with `postgres:17-alpine`, `redis:7-alpine`, `backend`, `worker`, and `frontend`.
2. Initialize `backend/` with FastAPI, Pydantic v2, `asyncpg` / `psycopg`, `redis.asyncio`, and `pytest` + `pytest-html`.
3. Define PostgreSQL schema (`devices`, `events`, `rules`, `incidents`, `rule_evaluations`) with idempotency and partial unique indexes.
4. Implement `/health` and `/ready` endpoints.

## Phase 2: Device & Event Ingestion
5. Build `POST /api/v1/events` and `POST /api/v1/events/batch` with strict Pydantic validation (`422` on malformed).
6. Implement idempotent persistence (`ON CONFLICT DO NOTHING`) and `GREATEST(last_seen_at, timestamp)` device updates.
7. Push accepted `event_id`s to Redis Stream (`events:stream`).

## Phase 3: Rule Engine, Heartbeat Sweeper & Incident Manager
8. Build the Redis Stream consumer worker (`XREADGROUP` + `XACK` + `XAUTOCLAIM` + DLQ).
9. Implement rule evaluation:
   - `THRESHOLD` (e.g., `temperature > 80`)
   - `EVENT_TYPE` (e.g., `event_type == "error"`)
   - `HEARTBEAT` (periodic sweeper checking `now() - last_seen_at > duration`)
10. Implement incident deduplication (`OPEN` / `ACKNOWLEDGED` partial unique index) and `rule_evaluations` audit logging.
11. Add async notification adapter with exponential backoff retry.
12. Publish live updates to Redis Pub/Sub (`ops:live`).

## Phase 4: Live Operations Dashboard (Angular)
13. Scaffold Angular (Latest, Standalone + Signals + Zoneless + Tailwind CSS).
14. Build `SseService` (`EventSource` + Signal store + auto-reconnect + `since` backfill).
15. Build views: Device Status Table, Live Event Feed, Incidents List (Ack/Resolve + inspect events), and Rule Builder.

## Phase 5: Device Simulator & Automated Tests
16. Build `simulator/simulator.py` demonstrating normal telemetry, anomaly spikes, disconnect, local offline buffering, burst replay, and duplicate injection.
17. Write `pytest` suite covering normal flows and all 6 failure scenarios.
18. Generate self-contained HTML test report (`backend/reports/test_report.html`).
