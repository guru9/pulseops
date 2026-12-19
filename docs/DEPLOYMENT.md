# Deployment, Monitoring & Scaling Notes

## 1. Local Deployment (Prototype)
Run the entire stack with a single command:
```bash
docker compose up --build
```
Services: `postgres`, `redis`, `backend` (FastAPI), `worker` (Rule Engine + Heartbeat Sweeper), `frontend` (Angular).

---

## 2. Production Deployment Strategy
- **Compute**: Deploy `backend` (stateless FastAPI) and `worker` (stateless consumer) as separate containers on **ECS / Kubernetes / Cloud Run** so ingestion and rule evaluation scale independently.
- **Database**: Managed **PostgreSQL** (RDS / Cloud SQL) with read replicas for dashboard queries and automated daily backups. Partition `events` by `received_at` (monthly/weekly) as volume grows.
- **Queue**: Managed **Redis** (ElastiCache / Memorystore) with AOF persistence enabled for stream durability.
- **Frontend**: Build Angular static assets (`ng build`) and serve via CDN (CloudFront / Cloudflare) or Nginx.

---

## 3. Monitoring & Observability
- **Health & Readiness**: `/health` (process alive) and `/ready` (Postgres + Redis ping).
- **Structured Logging**: JSON logs with `request_id`, `device_id`, `event_id`, and `incident_id` for end-to-end tracing.
- **Key Metrics to Alert On**:
  - Redis Stream lag (`XLEN` / pending entries count)
  - Dead-Letter Queue (DLQ) size > 0
  - Ingestion `422` / `429` / `5xx` rates
  - Notification failure rate

---

## 4. Scaling Path
1. **Horizontal API Scaling**: Add FastAPI replicas behind a load balancer (stateless).
2. **Horizontal Worker Scaling**: Add Redis Stream consumer replicas in the same consumer group; Redis distributes partitions/messages automatically.
3. **High-Volume Ingestion**: If device fleet grows to 100k+ devices, place a lightweight ingestion buffer (e.g., Kafka or Kinesis) in front of Postgres batch-inserts.
