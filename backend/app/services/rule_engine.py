import logging
from datetime import UTC, datetime
from typing import Protocol

logger = logging.getLogger(__name__)

from app.models.events import EventIn
from app.models.rules import IncidentOut, NotificationStatus, RuleOut, RuleType


class Notifier(Protocol):
    async def notify(self, incident: IncidentOut) -> bool:
        """Returns True if notification succeeded, False if failed."""
        ...


def evaluate_rule_on_event(rule: RuleOut, event: EventIn) -> tuple[bool, str]:
    if not rule.enabled:
        return False, "Rule is disabled"

    if rule.rule_type == RuleType.THRESHOLD:
        field = rule.condition.get("field")
        op = rule.condition.get("op", ">")
        threshold = rule.condition.get("value")
        val = event.payload.get(field) if field else None
        if val is None or threshold is None:
            return False, f"Missing field '{field}' or threshold"
        matched = (
            (val > threshold)
            if op == ">"
            else (val >= threshold)
            if op == ">="
            else (val < threshold)
            if op == "<"
            else (val == threshold)
        )
        return matched, f"{field}={val} {op} {threshold} -> {matched}"

    if rule.rule_type == RuleType.EVENT_TYPE:
        expected = rule.condition.get("event_type")
        matched = event.event_type == expected
        return matched, f"event_type={event.event_type} == {expected} -> {matched}"

    return False, f"Rule type {rule.rule_type} not evaluated per-event"


def evaluate_heartbeat_silence(
    rule: RuleOut, last_seen_at: datetime | None, now: datetime | None = None
) -> tuple[bool, str]:
    if not rule.enabled or rule.rule_type != RuleType.HEARTBEAT:
        return False, "Not an active HEARTBEAT rule"
    if last_seen_at is None:
        return False, "Device has never reported"
    now = now or datetime.now(UTC)
    timeout = float(rule.condition.get("timeout_seconds", 60))
    elapsed = (now - last_seen_at).total_seconds()
    matched = elapsed > timeout
    return matched, f"elapsed={elapsed:.1f}s > timeout={timeout}s -> {matched}"


async def notify_with_retry(notifier: Notifier, incident: IncidentOut, retries: int = 2) -> NotificationStatus:
    for _ in range(retries + 1):
        try:
            if await notifier.notify(incident):
                return NotificationStatus.SENT
        except (ConnectionError, TimeoutError, RuntimeError) as exc:
            logger.warning("Notification attempt failed for incident %s: %s", incident.id, exc)
    return NotificationStatus.FAILED


class RedisPubSubNotifier:
    """Publishes incident notifications to a Redis Pub/Sub channel."""

    def __init__(self, redis_client, channel: str = "ops:notifications") -> None:
        self.redis = redis_client
        self.channel = channel

    async def notify(self, incident: IncidentOut) -> bool:
        await self.redis.publish(self.channel, incident.model_dump_json())
        return True
