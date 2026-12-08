from typing import Any

import httpx

from app.core.config import Settings


class RipeStatClient:
    """Small, bounded RIPEstat client; callers decide whether to cache/fallback."""

    def __init__(self, settings: Settings) -> None:
        self.base_url = settings.ripestat_base_url.rstrip("/")
        self.timeout = httpx.Timeout(settings.ripestat_timeout_seconds)

    async def get(self, resource: str, query: str) -> dict[str, Any]:
        url = f"{self.base_url}/{resource}/data.json"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url, params={"resource": query})
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise ValueError("RIPEstat returned an unexpected payload")
            return payload

    async def routing_status(self, query: str) -> dict[str, Any]:
        return await self.get("routing-status", query)
