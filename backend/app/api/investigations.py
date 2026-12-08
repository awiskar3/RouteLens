from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.database import get_session
from app.models import EvidenceRecord, Investigation, InvestigationStep, User
from app.schemas.investigations import InvestigationRequest, InvestigationResponse
from app.services.analyst import investigate_async
from app.services.dependencies import optional_user

router = APIRouter(prefix="/api/v1/investigations", tags=["investigations"])


@router.post("", response_model=InvestigationResponse)
async def create_investigation(payload: InvestigationRequest, settings: Settings = Depends(get_settings), user: User | None = Depends(optional_user), session: AsyncSession = Depends(get_session)) -> InvestigationResponse:
    result = await investigate_async(payload.question, settings)
    if user:
        row = Investigation(id=result.id, user_id=user.id, question=result.question, status=result.status, answer=result.answer)
        session.add(row)
        for step in result.steps:
            session.add(InvestigationStep(investigation_id=row.id, tool_name=step.tool_name, arguments=step.arguments, result=step.evidence, status=step.status))
            if step.evidence is not None:
                session.add(EvidenceRecord(investigation_id=row.id, source_type=step.tool_name, source_id=str(result.id), snapshot=step.evidence))
        await session.commit()
    return result


@router.get("", response_model=list[InvestigationResponse])
async def investigation_history(user: User = Depends(optional_user), session: AsyncSession = Depends(get_session)) -> list[InvestigationResponse]:
    if user is None:
        return []
    rows = (await session.scalars(select(Investigation).where(Investigation.user_id == user.id).order_by(Investigation.created_at.desc()).limit(50))).all()
    return [InvestigationResponse(id=row.id, question=row.question, status=row.status, answer=row.answer or "", steps=[], created_at=row.created_at) for row in rows]
