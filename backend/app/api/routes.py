from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.schemas.common import DataSource, HealthResponse, MetaResponse
from app.schemas.routing import PrefixSearchResponse
from app.schemas.asns import AsnSearchResponse
from app.schemas.events import BgpEventResponse
from app.services.asns import demo_asn_search, live_asn_search
from app.services.events import demo_events
from app.services.prefixes import demo_prefix_search, live_prefix_search

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health() -> HealthResponse:
    return HealthResponse()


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
