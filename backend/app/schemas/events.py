from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel

from app.schemas.common import DataSource


class BgpEventResponse(BaseModel):
    id: UUID
    observed_at: datetime
    collector: str
    peer_asn: int
    prefix: str
    event_type: Literal["announce", "withdraw"]
    origin_asn: int | None = None
    as_path: list[int] | None = None
    source: DataSource
