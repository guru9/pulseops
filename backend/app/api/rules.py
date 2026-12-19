from datetime import UTC, datetime
from typing import Annotated, Protocol
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status

from app.models.rules import (
    IncidentOut,
    IncidentPatch,
    IncidentStatus,
    NotificationStatus,
    RuleIn,
    RuleOut,
)

router = APIRouter(prefix="/api/v1", tags=["rules-and-incidents"])


class RuleIncidentStore(Protocol):
    async def create_rule(self, rule: RuleIn) -> RuleOut: ...
    async def list_rules(self) -> list[RuleOut]: ...
    async def list_incidents(self) -> list[IncidentOut]: ...
    async def update_incident_status(self, incident_id: UUID, new_status: IncidentStatus) -> IncidentOut | None: ...


class InMemoryRuleIncidentStore:
    """Default lightweight store for local/test usage; swapped with Postgres in production."""

    def __init__(self) -> None:
        self.rules: list[RuleOut] = []
        self.incidents: dict[UUID, IncidentOut] = {}
        self.devices: dict[str, dict[str, str]] = {}

    async def create_rule(self, rule: RuleIn) -> RuleOut:
        out = RuleOut(id=uuid4(), created_at=datetime.now(UTC), **rule.model_dump())
        self.rules.append(out)
        return out

    async def list_rules(self) -> list[RuleOut]:
        return self.rules

    async def list_incidents(self) -> list[IncidentOut]:
        return list(self.incidents.values())

    async def update_incident_status(self, incident_id: UUID, new_status: IncidentStatus) -> IncidentOut | None:
        inc = self.incidents.get(incident_id)
        if not inc:
            return None
        now = datetime.now(UTC)
        inc.status = new_status
        if new_status == IncidentStatus.ACKNOWLEDGED:
            inc.acknowledged_at = now
        elif new_status == IncidentStatus.RESOLVED:
            inc.resolved_at = now
        return inc


_default_store = InMemoryRuleIncidentStore()


def get_rule_incident_store() -> RuleIncidentStore:
    return _default_store


@router.post("/rules", status_code=status.HTTP_201_CREATED, response_model=RuleOut)
async def create_rule(
    rule: RuleIn, store: Annotated[RuleIncidentStore, Depends(get_rule_incident_store)]
) -> RuleOut:
    return await store.create_rule(rule)


@router.get("/rules", response_model=list[RuleOut])
async def list_rules(store: Annotated[RuleIncidentStore, Depends(get_rule_incident_store)]) -> list[RuleOut]:
    return await store.list_rules()


@router.get("/devices")
async def list_devices() -> list[dict[str, str]]:
    return list(_default_store.devices.values())


@router.post("/devices/{device_id}/offline")
async def mark_device_offline(device_id: str) -> dict[str, str]:
    dev = _default_store.devices.get(device_id)
    if not dev:
        raise HTTPException(status_code=404, detail="Device not found")
    dev["status"] = "OFFLINE"
    return dev


@router.get("/incidents", response_model=list[IncidentOut])
async def list_incidents(store: Annotated[RuleIncidentStore, Depends(get_rule_incident_store)]) -> list[IncidentOut]:
    return await store.list_incidents()


@router.patch("/incidents/{incident_id}", response_model=IncidentOut)
async def patch_incident(
    incident_id: UUID,
    patch: IncidentPatch,
    store: Annotated[RuleIncidentStore, Depends(get_rule_incident_store)],
) -> IncidentOut:
    updated = await store.update_incident_status(incident_id, patch.status)
    if not updated:
        raise HTTPException(status_code=404, detail="Incident not found")
    return updated


def evaluate_and_record_incidents(event) -> None:
    """Evaluate active rules against an ingested event and create/update deduplicated incidents."""
    from app.services.rule_engine import evaluate_rule_on_event

    now = datetime.now(UTC)
    _default_store.devices[event.device_id] = {
        "device_id": event.device_id,
        "status": "ONLINE",
        "last_seen_at": event.timestamp.isoformat(),
    }
    for rule in _default_store.rules:
        matched, reason = evaluate_rule_on_event(rule, event)
        if not matched:
            continue
        existing = next(
            (
                inc
                for inc in _default_store.incidents.values()
                if inc.device_id == event.device_id
                and inc.rule_id == rule.id
                and inc.status in (IncidentStatus.OPEN, IncidentStatus.ACKNOWLEDGED)
            ),
            None,
        )
        if existing:
            existing.occurrence_count += 1
            existing.last_triggered_at = now
        else:
            inc_id = uuid4()
            _default_store.incidents[inc_id] = IncidentOut(
                id=inc_id,
                device_id=event.device_id,
                rule_id=rule.id,
                status=IncidentStatus.OPEN,
                severity=rule.severity,
                summary=f"{rule.name}: {reason}",
                occurrence_count=1,
                notification_status=NotificationStatus.SENT,
                first_triggered_at=now,
                last_triggered_at=now,
            )
