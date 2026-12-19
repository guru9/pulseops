# Requirement Analysis & Best Solutions

## 1. Problem Statement Breakdown

The client operates a fleet of devices across multiple locations that continuously emit events, occasionally go offline, and reconnect with bursts of buffered data. The platform must provide:
1. **Device & Event Ingestion**: Handle out-of-order events, duplicates, disconnects/reconnects, sudden bursts, and malformed payloads.
2. **Rules & Incident Management**: Threshold rules, heartbeat/silence rules, and event-type rules with incident lifecycle (`OPEN` → `ACKNOWLEDGED` → `RESOLVED`) and no alert storms.
3. **Live Operations Dashboard**: Real-time updates without page refresh, graceful handling of connection drops, and operational stats.
4. **Reliability & Failure Handling**: Survive duplicate deliveries, worker crashes, notification outages, and ingestion spikes.
5. **Operational Visibility**: Health checks, structured logs, and auditability of why an incident was or was not created.

---

## 2. Technology Choices & Rationale

### Backend: FastAPI (Python)
- **Why**: Automatic strict payload validation via Pydantic v2 (clean `422` responses for malformed payloads), native `async/await` for high-concurrency ingestion and SSE streaming, and auto-generated OpenAPI (`/docs`).
- **Alternative**: Express/Fastify (TypeScript). Good for single-language TS repos, but requires manual Zod/Joi wiring and extra TypeScript build setup.

### Database: PostgreSQL 17
- **Why**: ACID transactions for incident state transitions, `UNIQUE` constraints (`ON CONFLICT DO NOTHING`) for idempotent event ingestion, `JSONB` for flexible event payloads, and partial unique indexes to prevent duplicate open incidents.
- **Alternative**: MongoDB (weaker transactional guarantees for concurrent incident deduplication) or SQLite (poor concurrency under burst + background workers).

### Queue & Real-Time Fan-Out: Redis (Streams + Pub/Sub)
- **Why**: A single lightweight service provides both:
  - **Redis Streams**: Durable work queue with consumer groups (`XREADGROUP`), acknowledgments (`XACK`), crash recovery (`XAUTOCLAIM`), and Dead-Letter Queue (DLQ) support.
  - **Redis Pub/Sub**: Low-latency fan-out to the FastAPI SSE endpoint for live dashboard updates.
- **Alternative**: Kafka/RabbitMQ (operational overkill for an 8–12h prototype).

### Frontend: Angular (Latest, Standalone + Signals + Zoneless + Tailwind CSS)
- **Why**:
  - **Signals + Zoneless** (`provideZonelessChangeDetection()`): SSE `EventSource` callbacks run outside Zone.js; updating a `signal()` directly triggers fine-grained DOM updates without `NgZone.run()` overhead.
  - **Computed Signals**: Operational stats (`onlineCount`, `openIncidents`) stay automatically in sync.
  - **Standalone Components**: Zero `NgModule` boilerplate.

### Device-to-Platform Protocol: HTTP/HTTPS `POST` (Single + Batch)
- **Why**: Works cleanly through NATs/firewalls, supports `202 Accepted` / `429 Too Many Requests` backpressure, and makes offline buffering + batch replay trivial.
- **Alternative**: MQTT (better for constrained hardware, but adds broker auth/ACL complexity).
