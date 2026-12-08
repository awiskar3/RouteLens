from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.schemas.common import DataSource, HealthResponse, MetaResponse
from app.schemas.routing import PrefixSearchResponse
from app.services.prefixes import demo_prefix_search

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
async def search_prefixes(query: str, settings: Settings = Depends(get_settings)) -> PrefixSearchResponse:
    return demo_prefix_search(query, settings.demo_mode)
