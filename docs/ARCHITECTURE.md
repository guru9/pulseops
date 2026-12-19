# Architecture & Failure Handling

## 1. High-Level Architecture

```mermaid
flowchart LR
    Sim["Device Simulator<br/>(Python httpx)"] -->|"POST /api/v1/events/batch<br/>(event_id = UUID)"| API["FastAPI Ingestion & REST API"]
    
    API -->|"1. Validate & Deduplicate<br/>2. Persist raw event"| DB[("PostgreSQL 17")]
    API -->|"3. Enqueue event_id"| Stream[("Redis Streams")]
    
    Stream -->|"XREADGROUP"| Worker["Rule & Incident Worker"]
    Sweeper["Heartbeat Sweeper<br/>(Every 5-10s)"] -->|"Check last_seen_at"| DB
    Sweeper -->|"Trigger silence incident"| Worker
    
    Worker -->|"Evaluate & Deduplicate"| DB
    Worker -->|"Async notify + retry"| Notifier["Notification Adapter"]
    Worker -->|"Publish live update"| PubSub["Redis Pub/Sub"]
    
    PubSub -->|"Push"| SSE["FastAPI SSE Gateway"]
    SSE -->|"EventSource + Last-Event-ID"| UI["Angular Dashboard<br/>(Signals + Zoneless)"]
    UI -->|"REST: Ack / Resolve / Rules"| API
```

---

## 2. Data Model Highlights

- **`devices`**: `id (PK)`, `name`, `location`, `status (ONLINE|OFFLINE|DEGRADED)`, `last_seen_at`, `metadata (JSONB)`.
- **`events`**: `event_id (PK, UUID)`, `device_id (FK)`, `event_type`, `timestamp (event time)`, `received_at (server time)`, `payload (JSONB)`.
- **`rules`**: `id (PK)`, `name`, `rule_type (THRESHOLD|EVENT_TYPE|HEARTBEAT)`, `condition (JSONB)`, `severity`, `enabled`.
- **`incidents`**: `id (PK)`, `device_id (FK)`, `rule_id (FK)`, `status (OPEN|ACKNOWLEDGED|RESOLVED)`, `occurrence_count`, `first_triggered_at`, `last_triggered_at`, `notification_status`.
  - **Partial Unique Index**: `CREATE UNIQUE INDEX idx_active_incident ON incidents (device_id, rule_id) WHERE status IN ('OPEN', 'ACKNOWLEDGED');`
- **`rule_evaluations`**: Audit log recording `event_id`, `rule_id`, `matched (bool)`, `reason`, `evaluated_at`.

---

## 3. Failure-Handling Guarantees

| Failure Scenario | Guarantee & Mechanism |
| :--- | :--- |
| **Duplicate Events** | `event_id` is the Primary Key; `INSERT ... ON CONFLICT DO NOTHING` makes ingestion idempotent (`202 Accepted` without re-enqueuing). |
| **Out-of-Order Events** | `device.last_seen_at = GREATEST(last_seen_at, event.timestamp)`. Old replayed events never roll back device freshness. |
| **Sudden Bursts** | Ingestion persists to Postgres + pushes to Redis Stream and returns `202 Accepted` immediately. Batch endpoint caps size and returns `429` under extreme load. |
| **Malformed Payloads** | Pydantic v2 rejects invalid schemas at the edge with `422 Unprocessable Entity`; nothing is persisted. |
| **Worker Crash** | Redis Streams Consumer Groups keep unacknowledged messages in the Pending Entries List (PEL); `XAUTOCLAIM` recovers them on restart. Poison messages move to a DLQ after 3 retries. |
| **Notification Outage** | Notification delivery is decoupled from incident creation. Retries use exponential backoff; failures mark `notification_status = FAILED` without losing the incident. |
| **Repeated Rule Matches** | Partial unique index on `(device_id, rule_id)` for active incidents increments `occurrence_count` instead of creating duplicate incidents. |
| **Dashboard Disconnect** | SSE `EventSource` auto-reconnects; Angular tracks `lastEventId` and fetches missed events via `GET /api/v1/events?since=...`. |

---

## 4. API Payload & Schema Snippets

### Event Ingestion (`POST /api/v1/events`)
```json
{
  "event_id": "550e8400-e29b-41d4-a716-446655440000",
  "device_id": "sim-dev-01",
  "event_type": "telemetry",
  "timestamp": "2026-12-19T09:00:00Z",
  "payload": { "temperature": 92.5, "battery": 88 }
}
```

### Rule Creation (`POST /api/v1/rules`)
```json
{
  "name": "High Temperature Alert",
  "rule_type": "THRESHOLD",
  "condition": { "field": "temperature", "op": ">", "value": 80 },
  "severity": "HIGH",
  "enabled": true
}
```
