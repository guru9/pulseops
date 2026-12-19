# PulseOps — FDE Value & Business Impact

Compared to a standard CRUD application, **PulseOps** is engineered for field reliability, operator trust, and zero data loss:

1. **No Alert Storms & Zero Duplicate Data**: `event_id` idempotency (`ON CONFLICT DO NOTHING`) + partial unique index `idx_active_incident` guarantees **1 active incident per `(device, rule)`**, eliminating operator alert fatigue.
2. **True Fleet Visibility Across Network Drops**: `GREATEST(last_seen_at, event.timestamp)` + `HEARTBEAT` silence detection + batch replay (`POST /events/batch`) ensures accurate online/offline status even when devices go offline and burst-replay later.
3. **Resilience Under Bursts & Notification Outages**: `202 Accepted` + Redis Streams decouples ingestion from processing, and async retries (`NotificationStatus.FAILED`) ensure incidents are never lost.
4. **Auditability & Day-1 Production Readiness**: `rule_evaluations` audit trail, `/health` & `/ready` probes, `10` automated tests with HTML reporting, and a 7-stage GitHub Actions CI/CD pipeline.
