from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models import Incident, IncidentNote, Prefix, User
from app.schemas.incidents import IncidentCandidate, IncidentNoteCreate, IncidentStatusUpdate
from app.services.incidents import detect_moas, detect_origin_change
from app.services.dependencies import current_user
from app.services.reports import incident_pdf

router = APIRouter(prefix="/api/v1/incidents", tags=["incidents"])


@router.get("", response_model=list[IncidentCandidate])
async def list_incidents(session: AsyncSession = Depends(get_session)) -> list[IncidentCandidate]:
    candidates = [detect_origin_change("103.1.0.0/16", 6453, 13335), detect_moas("185.60.216.0/22", [13335, 6453])]
    demo = [candidate for candidate in candidates if candidate is not None]
    try:
        rows = (await session.execute(select(Incident, Prefix).join(Prefix, Prefix.id == Incident.prefix_id))).all()
        persisted = [IncidentCandidate(id=incident.id, prefix=prefix.normalized, detection_type=incident.detection_type, severity=incident.severity, status=incident.status, observed_at=incident.created_at, summary=incident.summary, evidence=incident.evidence, source="cached") for incident, prefix in rows]
        return persisted + demo
    except Exception:
        return demo


@router.patch("/{incident_id}", response_model=dict[str, str])
async def update_incident(incident_id: UUID, payload: IncidentStatusUpdate, user: User = Depends(current_user), session: AsyncSession = Depends(get_session)) -> dict[str, str]:
    incident = await session.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found.")
    incident.status = payload.status
    await session.commit()
    return {"id": str(incident.id), "status": incident.status}


@router.post("/{incident_id}/notes", response_model=dict[str, str], status_code=201)
async def add_incident_note(incident_id: UUID, payload: IncidentNoteCreate, user: User = Depends(current_user), session: AsyncSession = Depends(get_session)) -> dict[str, str]:
    incident = await session.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found.")
    note = IncidentNote(incident_id=incident.id, user_id=user.id, body=payload.body)
    session.add(note)
    await session.commit()
    return {"id": str(note.id), "body": note.body}


@router.get("/{incident_id}/report.pdf", response_class=Response)
async def download_incident_report(incident_id: UUID, session: AsyncSession = Depends(get_session)) -> Response:
    incident = await session.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found.")
    prefix = await session.get(Prefix, incident.prefix_id)
    pdf = incident_pdf("RouteLens Incident Report", prefix.normalized if prefix else str(incident.prefix_id), incident.status, incident.severity, incident.summary, incident.evidence)
    return Response(content=pdf, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="incident-{incident_id}.pdf"'})
