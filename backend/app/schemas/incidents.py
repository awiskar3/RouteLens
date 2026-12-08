from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import DataSource


class IncidentCandidate(BaseModel):
    id: UUID
    prefix: str
    detection_type: Literal["origin_change", "moas", "visibility_change", "withdrawal_burst", "path_change"]
    severity: Literal["low", "medium", "high"]
    status: Literal["open", "investigating", "resolved"] = "open"
    observed_at: datetime
    summary: str
    evidence: dict[str, object]
    source: DataSource = DataSource.demo


class IncidentStatusUpdate(BaseModel):
    status: Literal["open", "investigating", "resolved"]


class IncidentNoteCreate(BaseModel):
    body: str = Field(min_length=1, max_length=5000)
