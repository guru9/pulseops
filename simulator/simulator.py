"""Lightweight PulseOps Device Simulator.

Demonstrates:
1. Normal telemetry generation
2. Anomaly spikes (temperature > 80)
3. Temporary disconnect + local JSONL offline buffering
4. Reconnect + burst replay of buffered events
5. Duplicate event_id injection
"""

import argparse
import asyncio
import json
import random
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import httpx

BUFFER_FILE = Path(__file__).parent / "offline_buffer.jsonl"


def make_event(device_id: str, anomaly: bool = False) -> dict:
    temp = round(random.uniform(82.0, 98.0) if anomaly else random.uniform(22.0, 35.0), 2)
    return {
        "event_id": str(uuid4()),
        "device_id": device_id,
        "event_type": "telemetry",
        "timestamp": datetime.now(UTC).isoformat(),
        "payload": {"temperature": temp, "battery": random.randint(40, 100)},
    }


def append_buffer(event: dict) -> None:
    with BUFFER_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")


def pop_buffer() -> list[dict]:
    if not BUFFER_FILE.exists():
        return []
    lines = [line.strip() for line in BUFFER_FILE.read_text(encoding="utf-8").splitlines() if line.strip()]
    BUFFER_FILE.unlink(missing_ok=True)
    return [json.loads(line) for line in lines]


async def run_simulator(base_url: str, num_devices: int, interval: float, cycles: int) -> None:
    devices = [f"sim-dev-{i:02d}" for i in range(1, num_devices + 1)]
    async with httpx.AsyncClient(base_url=base_url, timeout=5.0) as client:
        for cycle in range(1, cycles + 1):
            # Simulate offline window on cycle 3
            if cycle == 3:
                print(f"[Cycle {cycle}] Simulating network disconnect -> buffering locally...")
                for dev in devices:
                    append_buffer(make_event(dev, anomaly=False))
                await asyncio.sleep(interval)
                continue

            # Replay buffered events on cycle 4
            if cycle == 4:
                buffered = pop_buffer()
                if buffered:
                    print(f"[Cycle {cycle}] Reconnected -> replaying {len(buffered)} buffered events + 1 duplicate...")
                    buffered.append(buffered[0])  # inject duplicate
                    res = await client.post("/api/v1/events/batch", json={"events": buffered})
                    print(f"  Batch replay response: {res.status_code} {res.json()}")

            for dev in devices:
                ev = make_event(dev, anomaly=(cycle == 2 and dev == devices[0]))
                res = await client.post("/api/v1/events", json=ev)
                print(f"[Cycle {cycle}] {dev} -> {res.status_code} {res.json()}")

            await asyncio.sleep(interval)


def main() -> None:
    parser = argparse.ArgumentParser(description="PulseOps Device Simulator")
    parser.add_argument("--url", default="http://localhost:8000", help="Backend base URL")
    parser.add_argument("--devices", type=int, default=3, help="Number of simulated devices")
    parser.add_argument("--interval", type=float, default=1.5, help="Seconds between cycles")
    parser.add_argument("--cycles", type=int, default=5, help="Number of simulation cycles")
    args = parser.parse_args()
    asyncio.run(run_simulator(args.url, args.devices, args.interval, args.cycles))


if __name__ == "__main__":
    main()
