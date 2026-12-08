from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.schemas.common import DataSource
from app.schemas.overview import OverviewMetrics, OverviewResponse

router = APIRouter(prefix="/api/v1/overview", tags=["overview"])


@router.get("", response_model=OverviewResponse)
async def overview(settings: Settings = Depends(get_settings)) -> OverviewResponse:
    source = DataSource.demo if settings.demo_mode else DataSource.cached
    return OverviewResponse(metrics=OverviewMetrics(monitored_prefixes=1284, observed_asns=18492, announcements_24h=284600, potential_anomalies=7, source=source))
