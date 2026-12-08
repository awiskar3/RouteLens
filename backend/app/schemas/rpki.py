from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from app.schemas.common import DataSource


class RpkiResponse(BaseModel):
    prefix: str
    asn: int
    status: Literal["valid", "invalid_asn", "invalid_length", "unknown"]
    description: str | None = None
    source: DataSource
    retrieved_at: datetime
