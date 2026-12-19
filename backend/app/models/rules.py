from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class RuleType(StrEnum):
    THRESHOLD = "THRESHOLD"
    EVENT_TYPE = "EVENT_TYPE"
    HEARTBEAT = "HEARTBEAT"


class Severity(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class IncidentStatus(StrEnum):
    OPEN = "OPEN"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RESOLVED = "RESOLVED"


class NotificationStatus(StrEnum):
    PENDING = "PENDING"
    SENT = "SENT"
    FAILED = "FAILED"


class RuleIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    rule_type: RuleType
    condition: dict[str, Any] = Field(
        ...,
        description="e.g. {'field': 'temperature', 'op': '>', 'value': 80} or {'event_type': 'error'} or {'timeout_seconds': 60}",
    )
    severity: Severity = Severity.HIGH
    enabled: bool = True


class RuleOut(RuleIn):
    id: UUID
    created_at: datetime


class IncidentOut(BaseModel):
    id: UUID
    device_id: str
    rule_id: UUID
    status: IncidentStatus
    severity: Severity
    summary: str
    occurrence_count: int
    notification_status: NotificationStatus
    first_triggered_at: datetime
    last_triggered_at: datetime
    acknowledged_at: datetime | None = None
    resolved_at: datetime | None = None


class IncidentPatch(BaseModel):
    status: IncidentStatus
