from datetime import UTC, datetime, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient

from app.api.events import get_event_store, get_stream_publisher
from app.main import app
from app.models.events import EventIn


class FakeEventStore:
    def __init__(self) -> None:
        self.events: dict[str, EventIn] = {}
        self.devices_last_seen: dict[str, datetime] = {}

    async def upsert_device_and_insert_event(self, event: EventIn) -> bool:
        prev = self.devices_last_seen.get(event.device_id)
        if prev is None or event.timestamp > prev:
            self.devices_last_seen[event.device_id] = event.timestamp

        key = str(event.event_id)
        if key in self.events:
            return False
        self.events[key] = event
        return True


class FakeStreamPublisher:
    def __init__(self) -> None:
        self.published: list[tuple[str, str]] = []

    async def publish_event(self, event_id: str, device_id: str) -> str:
        self.published.append((event_id, device_id))
        return f"1-{len(self.published)}"


def _make_client():
    store = FakeEventStore()
    publisher = FakeStreamPublisher()
    app.dependency_overrides[get_event_store] = lambda: store
    app.dependency_overrides[get_stream_publisher] = lambda: publisher
    return TestClient(app), store, publisher


def test_ingest_single_and_duplicate_event():
    client, _store, publisher = _make_client()
    eid = str(uuid4())
    payload = {
        "event_id": eid,
        "device_id": "dev-01",
        "event_type": "telemetry",
        "timestamp": "2026-12-19T09:00:00Z",
        "payload": {"temperature": 72.5},
    }

    res1 = client.post("/api/v1/events", json=payload)
    assert res1.status_code == 202
    assert res1.json()["accepted"] == 1
    assert res1.json()["duplicates"] == 0

    # Duplicate delivery
    res2 = client.post("/api/v1/events", json=payload)
    assert res2.status_code == 202
    assert res2.json()["accepted"] == 0
    assert res2.json()["duplicates"] == 1
    assert len(publisher.published) == 1
    app.dependency_overrides.clear()


def test_ingest_batch_and_out_of_order_timestamp():
    client, store, _publisher = _make_client()
    now = datetime(2026, 12, 19, 9, 0, 0, tzinfo=UTC)
    older = now - timedelta(minutes=10)

    res = client.post(
        "/api/v1/events/batch",
        json={
            "events": [
                {
                    "event_id": str(uuid4()),
                    "device_id": "dev-02",
                    "event_type": "telemetry",
                    "timestamp": now.isoformat(),
                    "payload": {"temperature": 65},
                },
                {
                    "event_id": str(uuid4()),
                    "device_id": "dev-02",
                    "event_type": "telemetry",
                    "timestamp": older.isoformat(),
                    "payload": {"temperature": 60},
                },
            ]
        },
    )
    assert res.status_code == 202
    assert res.json()["accepted"] == 2
    assert store.devices_last_seen["dev-02"] == now
    app.dependency_overrides.clear()


def test_ingest_malformed_payload_returns_422():
    client, _, _ = _make_client()
    res = client.post("/api/v1/events", json={"device_id": "dev-01"})
    assert res.status_code == 422
    app.dependency_overrides.clear()
