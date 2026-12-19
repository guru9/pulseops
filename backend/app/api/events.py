import os
from typing import Annotated

import psycopg
import redis.asyncio as aioredis
from fastapi import APIRouter, Depends, status

from app.api.rules import evaluate_and_record_incidents
from app.models.events import BatchEventIn, EventIn, EventIngestResponse
from app.services.ingestion import (
    EventStore,
    PostgresEventStore,
    RedisStreamPublisher,
    StreamPublisher,
    ingest_events,
)

router = APIRouter(prefix="/api/v1/events", tags=["ingestion"])


async def get_event_store() -> EventStore:
    db_url = os.getenv("DATABASE_URL", "postgresql://pulseops:pulseops_secret@localhost:5432/pulseops")
    async with await psycopg.AsyncConnection.connect(db_url, autocommit=True) as conn:
        yield PostgresEventStore(conn)


async def get_stream_publisher() -> StreamPublisher:
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    client = aioredis.from_url(redis_url, decode_responses=True)
    try:
        yield RedisStreamPublisher(client)
    finally:
        await client.aclose()


@router.post("", status_code=status.HTTP_202_ACCEPTED, response_model=EventIngestResponse)
async def ingest_single_event(
    event: EventIn,
    store: Annotated[EventStore, Depends(get_event_store)],
    publisher: Annotated[StreamPublisher, Depends(get_stream_publisher)],
) -> EventIngestResponse:
    accepted, duplicates, stream_ids = await ingest_events([event], store, publisher)
    if accepted > 0:
        evaluate_and_record_incidents(event)
    return EventIngestResponse(accepted=accepted, duplicates=duplicates, stream_ids=stream_ids)


@router.post("/batch", status_code=status.HTTP_202_ACCEPTED, response_model=EventIngestResponse)
async def ingest_batch_events(
    batch: BatchEventIn,
    store: Annotated[EventStore, Depends(get_event_store)],
    publisher: Annotated[StreamPublisher, Depends(get_stream_publisher)],
) -> EventIngestResponse:
    accepted, duplicates, stream_ids = await ingest_events(batch.events, store, publisher)
    if accepted > 0:
        for ev in batch.events:
            evaluate_and_record_incidents(ev)
    return EventIngestResponse(accepted=accepted, duplicates=duplicates, stream_ids=stream_ids)
