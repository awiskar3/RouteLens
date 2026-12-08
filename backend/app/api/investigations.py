from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.schemas.investigations import InvestigationRequest, InvestigationResponse
from app.services.analyst import investigate_async

router = APIRouter(prefix="/api/v1/investigations", tags=["investigations"])


@router.post("", response_model=InvestigationResponse)
async def create_investigation(payload: InvestigationRequest, settings: Settings = Depends(get_settings)) -> InvestigationResponse:
    return await investigate_async(payload.question, settings)
