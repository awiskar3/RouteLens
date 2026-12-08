from datetime import datetime
from pydantic import BaseModel, Field


class BgpIngestRequest(BaseModel):
    collector: str = Field(min_length=1, max_length=80)
    peer_asn: int = Field(ge=1, le=4294967295)
    prefix: str = Field(min_length=1, max_length=64)
    event_type: str = Field(pattern="^(announce|withdraw)$")
    origin_asn: int | None = Field(default=None, ge=1, le=4294967295)
    as_path: list[int] | None = None
    observed_at: datetime
