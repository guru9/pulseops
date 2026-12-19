# Step 2: Device & Event Ingestion API (`feat/step-2-ingestion-api`)
- Implement `POST /api/v1/events` and `POST /api/v1/events/batch`.
- Enforce Pydantic v2 validation (`422` on malformed payloads).
- Persist events idempotently (`ON CONFLICT (event_id) DO NOTHING`) and update `device.last_seen_at = GREATEST(...)`.
- Publish accepted `event_id`s to Redis Stream (`events:stream`).
