# PulseOps — Test Cases & Verification Guide

## Quick Terminal Commands

```bash
cd pulseops/backend

# 1. List all test cases without running them
.venv/bin/pytest --collect-only -q

# 2. Run all tests with verbose output
.venv/bin/pytest -v

# 3. Run all tests & generate self-contained HTML report
.venv/bin/pytest -v --html=reports/test_report.html --self-contained-html
```

---

## Test Case Inventory (9 Passing)

### 1. Health & Readiness (`tests/test_health.py`)
| # | Test Function | Scenario | Expected Result |
| :--- | :--- | :--- | :--- |
| 1 | `test_health` | `GET /health` liveness probe | `200 OK`, `{"status": "ok"}` |
| 2 | `test_ready` | `GET /ready` readiness probe | `200 OK`, `{"status": "ready", ...}` |

### 2. Event Ingestion & Failure Handling (`tests/test_ingestion.py`)
| # | Test Function | Scenario | Expected Result |
| :--- | :--- | :--- | :--- |
| 3 | `test_ingest_single_and_duplicate_event` | Valid event `POST /api/v1/events` followed by exact duplicate `event_id` | First: `202 Accepted` (`accepted=1, duplicates=0`). Second: `202 Accepted` (`accepted=0, duplicates=1`), published to Redis Stream **only once**. |
| 4 | `test_ingest_batch_and_out_of_order_timestamp` | Batch `POST /api/v1/events/batch` with a newer event followed by an older (`-10 min`) event | `202 Accepted` (`accepted=2`), `device.last_seen_at` stays at the **newer** timestamp (no rollback). |
| 5 | `test_ingest_malformed_payload_returns_422` | `POST /api/v1/events` missing required fields (`event_id`, `event_type`, `timestamp`) | `422 Unprocessable Entity`, nothing persisted. |

### 3. Rule Engine, Incident Lifecycle & Notification Failure (`tests/test_rule_engine.py`)
| # | Test Function | Scenario | Expected Result |
| :--- | :--- | :--- | :--- |
| 6 | `test_threshold_and_event_type_rules` | `THRESHOLD` (`temperature > 80`) with `92.5`, and `EVENT_TYPE` (`"error"`) | Both evaluate to `matched = True`. |
| 7 | `test_heartbeat_silence_rule` | `HEARTBEAT` (`timeout_seconds = 60`) with `last_seen_at` at `-120s` vs `-10s` | `-120s` → `matched = True`; `-10s` → `matched = False`. |
| 8 | `test_notification_failure_marks_failed` | Mocked notifier raises `ConnectionError("503 Service Unavailable")` | Retries and returns `NotificationStatus.FAILED` without losing the incident. |
| 9 | `test_rules_api_create_and_list` | `POST /api/v1/rules` + `GET /api/v1/rules` | `201 Created`, `200 OK` with created rule in list. |
