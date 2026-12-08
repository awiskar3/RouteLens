from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import DataSource


class PrefixSearchResult(BaseModel):
    prefix: str
    address_family: int
    origin_asns: list[int] = Field(default_factory=list)
    visibility: str
    first_seen: str | None = None
    last_seen: str | None = None
    related_prefixes: list[str] = Field(default_factory=list)
    source: DataSource
    retrieved_at: datetime


class PrefixSearchResponse(BaseModel):
    query: str
    normalized_query: str
    results: list[PrefixSearchResult]
