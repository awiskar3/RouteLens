from typing import Any
import time

import httpx

from app.core.config import Settings

_cache: dict[tuple[str, str], tuple[float, dict[str, Any]]] = {}


class RipeStatClient:
    """Small, bounded RIPEstat client; callers decide whether to cache/fallback."""

    def __init__(self, settings: Settings) -> None:
        self.base_url = settings.ripestat_base_url.rstrip("/")
        self.timeout = httpx.Timeout(settings.ripestat_timeout_seconds)
        self.cache_seconds = settings.ripestat_cache_seconds

    async def get(self, resource: str, query: str, extra_params: dict[str, str] | None = None) -> dict[str, Any]:
        params = {"resource": query, **(extra_params or {})}
        key = (resource, "&".join(f"{key}={params[key]}" for key in sorted(params)))
        cached = _cache.get(key)
        if cached and time.monotonic() - cached[0] < self.cache_seconds:
            return {**cached[1], "_route_lens_source": "cached"}
        url = f"{self.base_url}/{resource}/data.json"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise ValueError("RIPEstat returned an unexpected payload")
            _cache[key] = (time.monotonic(), payload)
            return payload

    async def routing_status(self, query: str) -> dict[str, Any]:
        return await self.get("routing-status", query)

    async def rpki_validation(self, prefix: str, asn: int) -> dict[str, Any]:
        return await self.get("rpki-validation", str(asn), {"prefix": prefix})
