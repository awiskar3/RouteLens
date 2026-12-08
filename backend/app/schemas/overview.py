from pydantic import BaseModel

from app.schemas.common import DataSource


class OverviewMetrics(BaseModel):
    monitored_prefixes: int
    observed_asns: int
    announcements_24h: int
    potential_anomalies: int
    source: DataSource


class OverviewResponse(BaseModel):
    metrics: OverviewMetrics
