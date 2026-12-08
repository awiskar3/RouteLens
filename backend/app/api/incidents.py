from fastapi import APIRouter

from app.schemas.incidents import IncidentCandidate
from app.services.incidents import detect_moas, detect_origin_change

router = APIRouter(prefix="/api/v1/incidents", tags=["incidents"])


@router.get("", response_model=list[IncidentCandidate])
async def list_incidents() -> list[IncidentCandidate]:
    candidates = [detect_origin_change("103.1.0.0/16", 6453, 13335), detect_moas("185.60.216.0/22", [13335, 6453])]
    return [candidate for candidate in candidates if candidate is not None]
