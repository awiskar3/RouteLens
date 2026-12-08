from datetime import datetime, timezone
from uuid import uuid4

from app.schemas.incidents import IncidentCandidate


def detect_origin_change(prefix: str, previous_origin: int | None, new_origin: int | None, observed_at: datetime | None = None) -> IncidentCandidate | None:
    if previous_origin is None or new_origin is None or previous_origin == new_origin:
        return None
    timestamp = observed_at or datetime.now(timezone.utc)
    return IncidentCandidate(id=uuid4(), prefix=prefix, detection_type="origin_change", severity="high", observed_at=timestamp, summary=f"Origin AS changed from AS{previous_origin} to AS{new_origin}; requires investigation.", evidence={"previous_origin_asn": previous_origin, "new_origin_asn": new_origin, "confidence": "insufficient evidence for a hijack claim"})


def detect_moas(prefix: str, origins: list[int], observed_at: datetime | None = None) -> IncidentCandidate | None:
    unique = sorted(set(origins))
    if len(unique) < 2:
        return None
    return IncidentCandidate(id=uuid4(), prefix=prefix, detection_type="moas", severity="medium", observed_at=observed_at or datetime.now(timezone.utc), summary=f"Multiple origin ASNs observed for {prefix}; this is unusual and requires investigation.", evidence={"origin_asns": unique})
