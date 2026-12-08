"""Optional, bounded RIS Live collector.

This process is deliberately separate from FastAPI. It subscribes only to a
configured prefix/ASN filter and drops oldest queued events under pressure so a
public stream cannot exhaust API memory.
"""

import asyncio
import json
import os
from collections.abc import AsyncIterator
from typing import Any

import websockets
import httpx

RIS_URL = os.getenv("RIS_LIVE_URL", "wss://ris-live.ripe.net/v1/ws/")
FILTER = os.getenv("RIS_FILTER", "path ~ 6453")
QUEUE_LIMIT = int(os.getenv("RIS_QUEUE_LIMIT", "1000"))
API_URL = os.getenv("ROUTELENS_API_URL", "http://localhost:8000")
COLLECTOR_TOKEN = os.getenv("COLLECTOR_TOKEN", "development-collector-token")


class BoundedEvents:
    def __init__(self, limit: int) -> None:
        self.queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=limit)

    async def put(self, event: dict[str, Any]) -> None:
        if self.queue.full():
            _ = self.queue.get_nowait()
        await self.queue.put(event)

    async def __aiter__(self) -> AsyncIterator[dict[str, Any]]:
        while True:
            yield await self.queue.get()


async def collect(events: BoundedEvents) -> None:
    subscription = {"type": "ris_subscribe", "data": {"type": "UPDATE", "path": FILTER, "moreSpecific": True}}
    async with websockets.connect(f"{RIS_URL}?client=routelens-collector", ping_interval=20, close_timeout=5, max_size=2**20) as socket:
        await socket.send(json.dumps(subscription))
        async for raw in socket:
            payload = json.loads(raw)
            if payload.get("type") == "ris_message":
                await events.put(payload)


def normalize_message(payload: dict[str, Any]) -> list[dict[str, Any]]:
    data = payload.get("data", payload)
    attrs = data.get("attrs", {}) if isinstance(data, dict) else {}
    peer_info = data.get("peer")
    peer_value = data.get("peer_asn") or (peer_info.get("asn") if isinstance(peer_info, dict) else peer_info) or 64512
    peer = int(peer_value)
    collector = str(data.get("rrc") or data.get("host") or "ris-live")
    observed = data.get("timestamp") or data.get("time")
    if not observed:
        from datetime import datetime, timezone
        observed = datetime.now(timezone.utc).isoformat()
    path_raw = attrs.get("as_path") or attrs.get("as-path") or []
    path = [int(item) for item in path_raw if str(item).isdigit()]
    origin = path[-1] if path and isinstance(path[-1], int) else None
    events: list[dict[str, Any]] = []
    for prefix in data.get("announcements", []) or []:
        events.append({"collector": collector, "peer_asn": peer, "prefix": prefix, "event_type": "announce", "origin_asn": origin, "as_path": path, "observed_at": observed})
    for prefix in data.get("withdrawals", []) or []:
        events.append({"collector": collector, "peer_asn": peer, "prefix": prefix, "event_type": "withdraw", "origin_asn": None, "as_path": None, "observed_at": observed})
    return events


async def persist(events: BoundedEvents) -> None:
    async with httpx.AsyncClient(base_url=API_URL, timeout=8) as client:
        async for message in events:
            for event in normalize_message(message):
                try:
                    response = await client.post("/api/v1/bgp/events/ingest", headers={"X-Collector-Token": COLLECTOR_TOKEN}, json=event)
                    response.raise_for_status()
                except httpx.HTTPError as error:
                    print(f"event persistence failed: {error}", flush=True)


async def run() -> None:
    events = BoundedEvents(QUEUE_LIMIT)
    consumer = asyncio.create_task(persist(events))
    try:
        while True:
            try:
                await collect(events)
            except Exception as error:  # reconnect with bounded backoff; API is independent
                print(f"RIS collector reconnecting after error: {error}", flush=True)
                await asyncio.sleep(5)
    finally:
        consumer.cancel()


if __name__ == "__main__":
    asyncio.run(run())
