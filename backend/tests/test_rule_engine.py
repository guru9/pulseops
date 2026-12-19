from datetime import UTC, datetime, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app
from app.models.events import EventIn
from app.models.rules import (
    IncidentOut,
    IncidentStatus,
    NotificationStatus,
    RuleOut,
    RuleType,
    Severity,
)
from app.services.rule_engine import (
    evaluate_heartbeat_silence,
    evaluate_rule_on_event,
    notify_with_retry,
)

client = TestClient(app)


def test_threshold_and_event_type_rules():
    now = datetime.now(UTC)
    t_rule = RuleOut(
        id=uuid4(),
        name="High Temp",
        rule_type=RuleType.THRESHOLD,
        condition={"field": "temperature", "op": ">", "value": 80},
        severity=Severity.HIGH,
        enabled=True,
        created_at=now,
    )
    e_rule = RuleOut(
        id=uuid4(),
        name="Device Error",
        rule_type=RuleType.EVENT_TYPE,
        condition={"event_type": "error"},
        severity=Severity.CRITICAL,
        enabled=True,
        created_at=now,
    )

    hot_event = EventIn(
        event_id=uuid4(),
        device_id="dev-01",
        event_type="telemetry",
        timestamp=now,
        payload={"temperature": 92.5},
    )
    matched, _ = evaluate_rule_on_event(t_rule, hot_event)
    assert matched is True

    err_event = EventIn(
        event_id=uuid4(),
        device_id="dev-01",
        event_type="error",
        timestamp=now,
        payload={"code": "E_SENSOR"},
    )
    matched_err, _ = evaluate_rule_on_event(e_rule, err_event)
    assert matched_err is True


def test_heartbeat_silence_rule():
    now = datetime.now(UTC)
    hb_rule = RuleOut(
        id=uuid4(),
        name="Device Offline",
        rule_type=RuleType.HEARTBEAT,
        condition={"timeout_seconds": 60},
        severity=Severity.HIGH,
        enabled=True,
        created_at=now,
    )
    stale_seen = now - timedelta(seconds=120)
    matched, _ = evaluate_heartbeat_silence(hb_rule, stale_seen, now=now)
    assert matched is True

    fresh_seen = now - timedelta(seconds=10)
    matched_fresh, _ = evaluate_heartbeat_silence(hb_rule, fresh_seen, now=now)
    assert matched_fresh is False


async def test_notification_failure_marks_failed():
    class FailingNotifier:
        async def notify(self, incident: IncidentOut) -> bool:
            raise ConnectionError("503 Service Unavailable")

    now = datetime.now(UTC)
    inc = IncidentOut(
        id=uuid4(),
        device_id="dev-01",
        rule_id=uuid4(),
        status=IncidentStatus.OPEN,
        severity=Severity.HIGH,
        summary="High temp",
        occurrence_count=1,
        notification_status=NotificationStatus.PENDING,
        first_triggered_at=now,
        last_triggered_at=now,
    )
    status = await notify_with_retry(FailingNotifier(), inc, retries=1)
    assert status == NotificationStatus.FAILED


def test_rules_api_create_and_list():
    res = client.post(
        "/api/v1/rules",
        json={
            "name": "Temp > 80",
            "rule_type": "THRESHOLD",
            "condition": {"field": "temperature", "op": ">", "value": 80},
            "severity": "HIGH",
        },
    )
    assert res.status_code == 201
    list_res = client.get("/api/v1/rules")
    assert list_res.status_code == 200
    assert len(list_res.json()) >= 1


def test_incident_lifecycle_acknowledge_and_resolve():
    from app.api.rules import _default_store

    now = datetime.now(UTC)
    inc_id = uuid4()
    _default_store.incidents[inc_id] = IncidentOut(
        id=inc_id,
        device_id="dev-01",
        rule_id=uuid4(),
        status=IncidentStatus.OPEN,
        severity=Severity.HIGH,
        summary="High temp",
        occurrence_count=1,
        notification_status=NotificationStatus.SENT,
        first_triggered_at=now,
        last_triggered_at=now,
    )

    ack_res = client.patch(f"/api/v1/incidents/{inc_id}", json={"status": "ACKNOWLEDGED"})
    assert ack_res.status_code == 200
    assert ack_res.json()["status"] == "ACKNOWLEDGED"
    assert ack_res.json()["acknowledged_at"] is not None

    res_res = client.patch(f"/api/v1/incidents/{inc_id}", json={"status": "RESOLVED"})
    assert res_res.status_code == 200
    assert res_res.json()["status"] == "RESOLVED"
    assert res_res.json()["resolved_at"] is not None

    missing_res = client.patch(f"/api/v1/incidents/{uuid4()}", json={"status": "RESOLVED"})
    assert missing_res.status_code == 404
