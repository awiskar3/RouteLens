from uuid import UUID

from pydantic import BaseModel, Field


class WatchlistCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)


class WatchlistItemCreate(BaseModel):
    item_type: str = Field(pattern="^(prefix|asn)$")
    item_value: str = Field(min_length=1, max_length=80)
    label: str | None = Field(default=None, max_length=120)


class WatchlistItemResponse(WatchlistItemCreate):
    id: UUID


class WatchlistResponse(WatchlistCreate):
    id: UUID
    items: list[WatchlistItemResponse] = Field(default_factory=list)
