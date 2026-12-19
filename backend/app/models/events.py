from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class EventIn(BaseModel):
    event_id: UUID = Field(..., description="Client-generated UUID used as idempotency key")
    device_id: str = Field(..., min_length=1, max_length=128)
    event_type: str = Field(..., min_length=1, max_length=64)
    timestamp: datetime = Field(..., description="ISO-8601 UTC event generation time")
    payload: dict[str, Any] = Field(default_factory=dict)


class BatchEventIn(BaseModel):
    events: list[EventIn] = Field(..., min_length=1, max_length=100)


class EventIngestResponse(BaseModel):
    accepted: int
    duplicates: int
    stream_ids: list[str] = Field(default_factory=list)
