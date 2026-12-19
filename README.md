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

## Tooling, Frameworks & Verified Versions

| Category | Tool / Package | Verified Version |
| :--- | :--- | :--- |
| **Runtime** | Python / Node.js | `3.14.6` / `24.16.0` |
| **Backend** | `fastapi`, `uvicorn[standard]`, `pydantic`, `pydantic-settings` | `0.168.3`, `0.58.0`, `2.14.4`, `2.16.4` |
| **Database** | `postgres:17-alpine`, `psycopg[binary,pool]` | PostgreSQL `17` / `3.3.10` |
| **Queue & Cache** | `redis:7-alpine`, `redis` (Python `asyncio`) | Redis `7` / `8.2.1` |
| **Frontend** | `@angular/cli@latest`, `tailwindcss` | Angular `22+` (Standalone, Signals, Zoneless) |
| **Testing & QA** | `pytest`, `pytest-asyncio`, `pytest-html`, `httpx`, `ruff` | `9.2.0`, `1.5.0`, `4.2.0`, `0.29.0`, `0.17.8` |

### Local Backend Setup & Test Report Commands
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Lint
.venv/bin/ruff check .

# Run tests & generate self-contained HTML report
.venv/bin/pytest -v --html=reports/test_report.html --self-contained-html
```

### Local Frontend Setup & Serve (Angular)
```bash
cd frontend
npm ci           # Clean, deterministic install from package-lock.json
npm start        # Serves live dashboard at http://localhost:4200/
```

---

## Monorepo Root Commands (`Makefile`)

Run directly from `pulseops/`:
```bash
make test-list   # List all 9 pytest test cases
make test        # Run pytest -v
make report      # Run pytest & generate backend/reports/test_report.html
make lint        # Run ruff check .
make run         # Start FastAPI server on http://127.0.0.1:8000 (Swagger at /docs)
make sim         # Stream 3 simulated devices (sim-dev-01..03) & trigger incidents; click Refresh on dashboard
make sim-offline # Mark sim-dev-01 as OFFLINE (run after make sim, then click Refresh on dashboard)
```

## Implementation Steps & Branch Status
- **Step 1** (`feat/step-1-infra-db`) — Docker Compose, PostgreSQL 17 schema, FastAPI `/health` & `/ready` (**Done & Merged**)
- **Step 2** (`feat/step-2-ingestion-api`) — Idempotent event ingestion, batch endpoint, out-of-order safety (**Done & Merged**)
- **Step 3** (`feat/step-3-rule-engine`) — Rule engine (`THRESHOLD`, `EVENT_TYPE`, `HEARTBEAT`), incident API, notification retry (**Done & Merged**)
- **Step 4** (`feat/step-4-angular-dashboard`) — Angular (Standalone, Signals, Zoneless, Tailwind) dashboard (**Pending**)
- **Step 5** (`feat/step-5-simulator-tests`) — Lightweight device simulator + `TEST_CASES.md` (**Done & Merged**)

---

## Verification, Reports & Live Links
- **Live Operations Dashboard**: `http://localhost:4200/` (Angular Standalone + Signals + Zoneless)
- **Swagger / OpenAPI Docs**: `http://127.0.0.1:8000/docs`
- **Pytest HTML Test Report**: [backend/reports/test_report.html](backend/reports/test_report.html) (`10 passed`)
- **Test Case Inventory**: [docs/TEST_CASES.md](docs/TEST_CASES.md)
- **GitHub Actions CI/CD**: [PulseOps CI/CD](https://github.com/guru9/pulseops/actions) ([docs/CI_CD.md](docs/CI_CD.md))

### Screenshots

#### 1. PulseOps Live Operations Dashboard — Active Rule (`Active Rules: 1`)
![PulseOps Dashboard with Active Rule](docs/screenshots/dashboard_with_rule.png)

#### 2. FastAPI Swagger UI (`http://127.0.0.1:8000/docs`)
![PulseOps Swagger UI](docs/screenshots/swagger.png)
