import re
from datetime import datetime, timezone

from fastapi import HTTPException

from app.core.config import Settings
from app.integrations.ripestat import RipeStatClient
from app.schemas.asns import AsnSearchResponse, AsnSearchResult
from app.schemas.common import DataSource


def normalize_asn(value: str) -> int:
    match = re.fullmatch(r"(?:AS)?(\d{1,10})", value.strip(), flags=re.IGNORECASE)
    if not match:
        raise HTTPException(status_code=422, detail="Enter an ASN such as AS13335 or 13335.")
    asn = int(match.group(1))
    if not 1 <= asn <= 4294967295:
        raise HTTPException(status_code=422, detail="ASN must be between 1 and 4294967295.")
    return asn


async def live_asn_search(query: str, settings: Settings) -> AsnSearchResponse:
    asn = normalize_asn(query)
    payload = await RipeStatClient(settings).get("as-overview", f"AS{asn}")
    data = payload.get("data", {})
    return AsnSearchResponse(query=query, results=[AsnSearchResult(asn=asn, name=data.get("holder"), country=data.get("country"), announced_prefixes=((data.get("announced") or {}).get("v4") or {}).get("prefixes"), observed_neighbours=data.get("observed_neighbours"), source=DataSource.live, retrieved_at=datetime.now(timezone.utc))])


def demo_asn_search(query: str, demo_mode: bool) -> AsnSearchResponse:
    asn = normalize_asn(query)
    known = {13335: ("Cloudflare, Inc.", "US", 13000, 85), 15169: ("Google LLC", "US", 3000, 220), 6453: ("TATA Communications", "US", 9000, 760)}
    item = known.get(asn)
    if not item:
        return AsnSearchResponse(query=query)
    return AsnSearchResponse(query=query, results=[AsnSearchResult(asn=asn, name=item[0], country=item[1], announced_prefixes=item[2], observed_neighbours=item[3], source=DataSource.demo if demo_mode else DataSource.cached, retrieved_at=datetime.now(timezone.utc))])
