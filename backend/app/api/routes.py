import asyncio
import json

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.database import get_session
from app.models import BgpEvent, Prefix
from app.schemas.common import DataSource, HealthResponse, MetaResponse
from app.schemas.routing import PrefixSearchResponse
from app.schemas.asns import AsnSearchResponse
from app.schemas.events import BgpEventResponse
from app.schemas.ingest import BgpIngestRequest
from app.schemas.rpki import RpkiResponse
from app.services.asns import demo_asn_search, live_asn_search
from app.services.events import demo_events
from app.services.rpki import demo_rpki, live_rpki
from app.services.prefixes import normalize_prefix
from app.services.prefixes import demo_prefix_search, live_prefix_search

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health() -> HealthResponse:
    return HealthResponse()


@router.get("/health/ready", response_model=HealthResponse, tags=["system"])
async def readiness(session: AsyncSession = Depends(get_session)) -> HealthResponse:
    try:
        await session.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database is not ready.") from exc
    return HealthResponse(status="ready")


@router.get("/api/v1/meta", response_model=MetaResponse, tags=["system"])
async def meta(settings: Settings = Depends(get_settings)) -> MetaResponse:
    sources = [DataSource.live, DataSource.cached]
    if settings.demo_mode:
        sources.append(DataSource.demo)
    return MetaResponse(demo_mode=settings.demo_mode, supported_sources=sources)


@router.get("/api/v1/prefixes/search", response_model=PrefixSearchResponse, tags=["prefixes"])
async def search_prefixes(query: str, live: bool = False, settings: Settings = Depends(get_settings)) -> PrefixSearchResponse:
    if live:
        try:
            return await live_prefix_search(query, settings)
        except Exception:
            if not settings.demo_mode:
                raise
    return demo_prefix_search(query, settings.demo_mode)


@router.get("/api/v1/asns/search", response_model=AsnSearchResponse, tags=["asns"])
async def search_asns(query: str, live: bool = False, settings: Settings = Depends(get_settings)) -> AsnSearchResponse:
    if live:
        try:
            return await live_asn_search(query, settings)
        except Exception:
            if not settings.demo_mode:
                raise
    return demo_asn_search(query, settings.demo_mode)


@router.get("/api/v1/bgp/events", response_model=list[BgpEventResponse], tags=["bgp"])
async def bgp_events(session: AsyncSession = Depends(get_session)) -> list[BgpEventResponse]:
    try:
        rows = (await session.execute(select(BgpEvent, Prefix).join(Prefix, Prefix.id == BgpEvent.prefix_id).order_by(BgpEvent.observed_at.desc()).limit(100))).all()
        return [BgpEventResponse(id=event.id, observed_at=event.observed_at, collector=event.collector, peer_asn=event.peer_asn or 64512, prefix=prefix.normalized, event_type=event.event_type, origin_asn=event.origin_asn, as_path=event.as_path, source=event.source) for event, prefix in rows] or demo_events()
    except Exception:
        return demo_events()


@router.post("/api/v1/bgp/events/ingest", status_code=202, tags=["bgp"])
async def ingest_bgp_event(payload: BgpIngestRequest, x_collector_token: str | None = Header(default=None), settings: Settings = Depends(get_settings), session: AsyncSession = Depends(get_session)) -> dict[str, str]:
    if x_collector_token != settings.collector_token:
        raise HTTPException(status_code=401, detail="Invalid collector credentials.")
    normalized = str(normalize_prefix(payload.prefix))
    prefix = await session.scalar(select(Prefix).where(Prefix.normalized == normalized))
    if prefix is None:
        network = normalize_prefix(normalized)
        prefix = Prefix(normalized=normalized, address_family=network.version)
        session.add(prefix)
        await session.flush()
    event = BgpEvent(prefix_id=prefix.id, collector=payload.collector, event_type=payload.event_type, peer_asn=payload.peer_asn, origin_asn=payload.origin_asn, as_path=payload.as_path, source="live", observed_at=payload.observed_at)
    session.add(event)
    await session.commit()
    return {"id": str(event.id), "source": "live"}


@router.get("/api/v1/bgp/stream", tags=["bgp"])
async def bgp_stream(limit: int = Query(default=12, ge=1, le=50), session: AsyncSession = Depends(get_session)) -> StreamingResponse:
    async def events():
        rows = demo_events()
        seen: set[str] = set()
        for index in range(limit):
            await asyncio.sleep(0.4 if index else 0)
            try:
                persisted = (await session.execute(select(BgpEvent, Prefix).join(Prefix, Prefix.id == BgpEvent.prefix_id).order_by(BgpEvent.observed_at.desc()).limit(20))).all()
            except Exception:
                persisted = []
            event = None
            for stored, prefix in persisted:
                if str(stored.id) not in seen:
                    seen.add(str(stored.id))
                    event = BgpEventResponse(id=stored.id, observed_at=stored.observed_at, collector=stored.collector, peer_asn=stored.peer_asn or 64512, prefix=prefix.normalized, event_type=stored.event_type, origin_asn=stored.origin_asn, as_path=stored.as_path, source=stored.source)
                    break
            event = event or rows[index % len(rows)]
            yield f"event: bgp\ndata: {json.dumps(event.model_dump(mode='json'))}\n\n"
        yield "event: end\ndata: {\"source\":\"demo\"}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"})


@router.get("/api/v1/rpki", response_model=RpkiResponse, tags=["rpki"])
async def rpki(prefix: str, asn: str, live: bool = False, settings: Settings = Depends(get_settings)) -> RpkiResponse:
    if live:
        try:
            return await live_rpki(prefix, asn, settings)
        except Exception:
            if not settings.demo_mode:
                raise
    return demo_rpki(prefix, asn)
