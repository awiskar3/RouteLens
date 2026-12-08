import asyncio
import json

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.database import get_session
from app.schemas.common import DataSource, HealthResponse, MetaResponse
from app.schemas.routing import PrefixSearchResponse
from app.schemas.asns import AsnSearchResponse
from app.schemas.events import BgpEventResponse
from app.schemas.rpki import RpkiResponse
from app.services.asns import demo_asn_search, live_asn_search
from app.services.events import demo_events
from app.services.rpki import demo_rpki, live_rpki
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
async def bgp_events() -> list[BgpEventResponse]:
    return demo_events()


@router.get("/api/v1/bgp/stream", tags=["bgp"])
async def bgp_stream(limit: int = Query(default=12, ge=1, le=50)) -> StreamingResponse:
    async def events():
        rows = demo_events()
        for index in range(limit):
            await asyncio.sleep(0.4 if index else 0)
            event = rows[index % len(rows)]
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
