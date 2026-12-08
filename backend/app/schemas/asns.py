from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import DataSource


class AsnSearchResult(BaseModel):
    asn: int
    name: str | None = None
    country: str | None = None
    announced_prefixes: int | None = None
    observed_neighbours: int | None = None
    source: DataSource
    retrieved_at: datetime


class AsnSearchResponse(BaseModel):
    query: str
    results: list[AsnSearchResult] = Field(default_factory=list)
