# PulseOps — Real-Time Operations & Fleet Monitoring Platform

**PulseOps** is a real-time operations platform for monitoring distributed device fleets, ingesting high-burst/out-of-order telemetry, evaluating stateful rules, managing deduplicated incidents, and streaming live updates to operators.

---

## Tech Stack (Latest Stable)

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Backend API** | **FastAPI** (Python 3.14+, Pydantic v2) | Async ingestion, REST API, SSE streaming, `/health` & `/ready` |
| **Database** | **PostgreSQL 17** | Source of truth for devices, events (idempotency), rules, incidents, audit logs |
| **Queue & Pub/Sub** | **Redis 7+** (Streams + Pub/Sub) | Durable event queue (consumer groups + DLQ) and real-time dashboard fan-out |
| **Frontend** | **Angular** (Latest, Standalone + Signals + Zoneless + Tailwind CSS) | Live operations dashboard with auto-reconnecting SSE |
| **Simulator** | **Python (`httpx`)** | Lightweight device simulator (normal telemetry, disconnects, offline buffering, burst replay, duplicates) |
| **Testing** | **pytest + pytest-html** | Automated unit/integration tests + self-contained HTML test report |
| **Containers** | **Docker & Docker Compose** | One-command local environment |

---

## Project Structure

```text
pulseops/
├── backend/
│   ├── app/
│   │   ├── api/            # FastAPI routers (events, devices, rules, incidents, stream, health)
│   │   ├── core/           # Config, DB pool, Redis client, structured logging
│   │   ├── models/         # Pydantic schemas & SQLAlchemy/SQL models
│   │   ├── services/       # Ingestion, Rule Engine, Incident Manager, Notifier
│   │   └── workers/        # Redis Stream consumer + Heartbeat Sweeper
│   ├── tests/              # Pytest suite (normal + failure scenarios)
│   ├── reports/            # Generated HTML/XML test reports
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/               # Angular (Standalone, Signals, Zoneless, Tailwind)
│   ├── src/app/
│   │   ├── core/           # SSE service, API client, Signal stores
│   │   └── features/       # Devices, Live Feed, Incidents, Rules
│   └── Dockerfile
├── simulator/              # Lightweight Python device simulator
│   ├── simulator.py
│   └── pyproject.toml
├── docs/
│   ├── REQUIREMENTS_AND_SOLUTIONS.md
│   ├── ARCHITECTURE.md
│   ├── DEPLOYMENT.md
│   └── IMPLEMENTATION_PLAN.md
├── docker-compose.yml
└── README.md
```

---

## Quick Start (Local Setup)

### Prerequisites
- Docker & Docker Compose
- Python 3.12+ (for local simulator/tests if running outside Docker)
- Node.js 22+ & Angular CLI (`npm i -g @angular/cli@latest`)

### 1. Start All Services
```bash
docker compose up --build
```
- **Dashboard**: `http://localhost:4200`
- **API & Swagger Docs**: `http://localhost:8000/docs`
- **Health / Readiness**: `http://localhost:8000/health` | `http://localhost:8000/ready`

### 2. Run the Device Simulator
```bash
cd simulator
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python simulator.py --devices 5 --interval 2
```

### 3. Run Tests & Generate Test Report
```bash
cd backend
pytest -v --html=reports/test_report.html --self-contained-html
```
Open `backend/reports/test_report.html` in any browser to view the full pass/fail report.

---

## Documentation
- [Requirement Analysis & Best Solutions](docs/REQUIREMENTS_AND_SOLUTIONS.md)
- [Architecture & Failure Handling](docs/ARCHITECTURE.md)
- [Deployment, Monitoring & Scaling](docs/DEPLOYMENT.md)
- [Step-by-Step Implementation Plan](docs/IMPLEMENTATION_PLAN.md)

---

## Tooling, Frameworks & Target Versions (Latest Stable)

| Category | Tool / Package | Target Version |
| :--- | :--- | :--- |
| **Runtime** | Python / Node.js | `3.14+` / `24+` |
| **Backend** | `fastapi`, `uvicorn[standard]`, `pydantic` | Latest (`0.115+`, `2.10+`) |
| **Database** | `postgres:17-alpine`, `psycopg[binary]`, `asyncpg` | PostgreSQL `17` / Latest drivers |
| **Queue & Cache** | `redis:7-alpine`, `redis` (Python `asyncio`) | Redis `7+` / Latest client |
| **Frontend** | `@angular/cli@latest`, `tailwindcss` | Angular `22+` (Standalone, Signals, Zoneless) |
| **Testing & QA** | `pytest`, `pytest-asyncio`, `pytest-html`, `httpx`, `ruff` | Latest |
