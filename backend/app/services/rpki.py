from datetime import datetime, timezone

from app.core.config import Settings
from app.integrations.ripestat import RipeStatClient
from app.schemas.common import DataSource
from app.schemas.rpki import RpkiResponse
from app.services.asns import normalize_asn
from app.services.prefixes import normalize_prefix


async def live_rpki(prefix: str, asn_value: str, settings: Settings) -> RpkiResponse:
    normalized_prefix = str(normalize_prefix(prefix))
    asn = normalize_asn(asn_value)
    payload = await RipeStatClient(settings).rpki_validation(normalized_prefix, asn)
    data = payload.get("data", {})
    status = data.get("status", "unknown")
    if status not in {"valid", "invalid_asn", "invalid_length", "unknown"}:
        status = "unknown"
    return RpkiResponse(prefix=normalized_prefix, asn=asn, status=status, description=data.get("description"), source=DataSource.cached if payload.get("_route_lens_source") == "cached" else DataSource.live, retrieved_at=datetime.now(timezone.utc))


def demo_rpki(prefix: str, asn_value: str) -> RpkiResponse:
    return RpkiResponse(prefix=str(normalize_prefix(prefix)), asn=normalize_asn(asn_value), status="unknown", description="No demo ROA evidence is asserted for this observation.", source=DataSource.demo, retrieved_at=datetime.now(timezone.utc))
