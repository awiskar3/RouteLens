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

RIS_URL = os.getenv("RIS_LIVE_URL", "wss://ris-live.ripe.net/v1/ws/")
FILTER = os.getenv("RIS_FILTER", "path ~ 6453")
QUEUE_LIMIT = int(os.getenv("RIS_QUEUE_LIMIT", "1000"))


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


async def run() -> None:
    events = BoundedEvents(QUEUE_LIMIT)
    while True:
        try:
            await collect(events)
        except Exception as error:  # reconnect with bounded backoff; API is independent
            print(f"RIS collector reconnecting after error: {error}", flush=True)
            await asyncio.sleep(5)


if __name__ == "__main__":
    asyncio.run(run())
