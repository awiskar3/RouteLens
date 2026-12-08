from datetime import datetime, timezone
from ipaddress import IPv4Network, IPv6Network, ip_network

from fastapi import HTTPException

from app.core.config import Settings
from app.integrations.ripestat import RipeStatClient
from app.schemas.common import DataSource
from app.schemas.routing import PrefixSearchResponse, PrefixSearchResult


def normalize_prefix(value: str) -> IPv4Network | IPv6Network:
    candidate = value.strip()
    try:
        network = ip_network(candidate, strict=False)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Enter a valid IPv4/IPv6 address or CIDR prefix.") from exc
    return network


def demo_prefix_search(query: str, demo_mode: bool) -> PrefixSearchResponse:
    network = normalize_prefix(query)
    normalized = str(network)
    now = datetime.now(timezone.utc)
    known = {"103.1.0.0/16": [6453], "8.8.8.0/24": [15169], "104.16.0.0/12": [13335]}
    if normalized in known:
        result = PrefixSearchResult(prefix=normalized, address_family=network.version, origin_asns=known[normalized], visibility="visible", source=DataSource.demo if demo_mode else DataSource.cached, retrieved_at=now)
        return PrefixSearchResponse(query=query, normalized_query=normalized, results=[result])
    return PrefixSearchResponse(query=query, normalized_query=normalized, results=[])


async def live_prefix_search(query: str, settings: Settings) -> PrefixSearchResponse:
    network = normalize_prefix(query)
    normalized = str(network)
    payload = await RipeStatClient(settings).routing_status(normalized)
    data = payload.get("data", {})
    origins = data.get("origins", [])
    result = PrefixSearchResult(
        prefix=normalized,
        address_family=network.version,
        origin_asns=[int(item["origin"]) for item in origins if str(item.get("origin", "")).isdigit()],
        visibility="visible" if origins else "not-observed",
        first_seen=(data.get("first_seen") or {}).get("time"),
        last_seen=(data.get("last_seen") or {}).get("time"),
        related_prefixes=[item["prefix"] for key in ("less_specifics", "more_specifics") for item in data.get(key, []) if item.get("prefix")],
        source=DataSource.cached if payload.get("_route_lens_source") == "cached" else DataSource.live,
        retrieved_at=datetime.now(timezone.utc),
    )
    return PrefixSearchResponse(query=query, normalized_query=normalized, results=[result])
