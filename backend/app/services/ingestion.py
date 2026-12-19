import json
from typing import Protocol

from app.models.events import EventIn


class EventStore(Protocol):
    async def upsert_device_and_insert_event(self, event: EventIn) -> bool:
        """Returns True if newly inserted, False if duplicate event_id."""
        ...


class StreamPublisher(Protocol):
    async def publish_event(self, event_id: str, device_id: str) -> str:
        """Publishes event_id to Redis Stream and returns stream entry ID."""
        ...


class PostgresEventStore:
    def __init__(self, conn) -> None:
        self.conn = conn

    async def upsert_device_and_insert_event(self, event: EventIn) -> bool:
        async with self.conn.cursor() as cur:
            await cur.execute(
                """
                INSERT INTO devices (id, name, status, last_seen_at)
                VALUES (%s, %s, 'ONLINE', %s)
                ON CONFLICT (id) DO UPDATE
                SET status = 'ONLINE',
                    last_seen_at = GREATEST(devices.last_seen_at, EXCLUDED.last_seen_at),
                    updated_at = NOW();
                """,
                (event.device_id, event.device_id, event.timestamp),
            )
            await cur.execute(
                """
                INSERT INTO events (event_id, device_id, event_type, timestamp, payload)
                VALUES (%s, %s, %s, %s, %s::jsonb)
                ON CONFLICT (event_id) DO NOTHING
                RETURNING event_id;
                """,
                (
                    str(event.event_id),
                    event.device_id,
                    event.event_type,
                    event.timestamp,
                    json.dumps(event.payload),
                ),
            )
            row = await cur.fetchone()
            return row is not None


class RedisStreamPublisher:
    def __init__(self, redis_client, stream_key: str = "events:stream") -> None:
        self.redis = redis_client
        self.stream_key = stream_key

    async def publish_event(self, event_id: str, device_id: str) -> str:
        entry_id = await self.redis.xadd(
            self.stream_key,
            {"event_id": event_id, "device_id": device_id},
        )
        return str(entry_id)


async def ingest_events(
    events: list[EventIn],
    store: EventStore,
    publisher: StreamPublisher,
) -> tuple[int, int, list[str]]:
    accepted = 0
    duplicates = 0
    stream_ids: list[str] = []

    for event in events:
        inserted = await store.upsert_device_and_insert_event(event)
        if inserted:
            accepted += 1
            sid = await publisher.publish_event(str(event.event_id), event.device_id)
            stream_ids.append(sid)
        else:
            duplicates += 1

    return accepted, duplicates, stream_ids
