from datetime import datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, Field


class DataSource(StrEnum):
    live = "live"
    cached = "cached"
    demo = "demo"


class HealthResponse(BaseModel):
    status: str = "ok"
    service: str = "routelens-api"
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class MetaResponse(BaseModel):
    product: str = "RouteLens"
    tagline: str = "Internet Routing Intelligence, Made Observable."
    demo_mode: bool
    supported_sources: list[DataSource]
