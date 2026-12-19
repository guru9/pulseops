# Step 5: Device Simulator & Automated Tests (`feat/step-5-simulator-tests`)

## What Was Built
- `simulator/simulator.py`: Async `httpx` device simulator demonstrating:
  - Normal telemetry generation (`temperature` 22–35°C)
  - Anomaly spike (`temperature > 80°C` on cycle 2)
  - Simulated disconnect (cycle 3) with local `offline_buffer.jsonl` persistence
  - Reconnect burst replay (cycle 4) via `POST /api/v1/events/batch` + duplicate `event_id` injection
- `simulator/requirements.txt`: `httpx>=0.29.0`

## How to Run & Verify
```bash
# 1. Run backend API (from pulseops/backend)
.venv/bin/uvicorn app.main:app --reload --port 8000

# 2. Run simulator (from pulseops/simulator)
../backend/.venv/bin/python simulator.py --devices 3 --interval 1.5 --cycles 5

# 3. Run full test suite & generate HTML report
cd ../backend
.venv/bin/ruff check .
.venv/bin/pytest -v --html=reports/test_report.html --self-contained-html
```

> **Note:** Rules are event-driven and only evaluate against *new* incoming events. After creating a rule, run `make sim` to stream simulated telemetry and trigger `OPEN` incidents (the dashboard auto-refreshes every 3 seconds).
