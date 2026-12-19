# Step 3: Rule Engine, Heartbeat Sweeper & Incident Manager (`feat/step-3-rule-engine`)
- Implement Redis Stream consumer (`XREADGROUP`, `XACK`, `XAUTOCLAIM`, DLQ).
- Implement `THRESHOLD`, `EVENT_TYPE`, and `HEARTBEAT` (periodic sweeper) rules.
- Implement incident deduplication via partial unique index and `rule_evaluations` audit log.
- Add async notification adapter with exponential backoff retry and Redis Pub/Sub fan-out.
