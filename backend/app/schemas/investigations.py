from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class InvestigationRequest(BaseModel):
    question: str = Field(min_length=5, max_length=2000)


class InvestigationStep(BaseModel):
    tool_name: str
    status: Literal["completed", "skipped", "failed"]
    arguments: dict[str, str]
    evidence: dict[str, object] | None = None


class InvestigationResponse(BaseModel):
    id: UUID
    question: str
    status: Literal["completed", "unsupported"]
    answer: str
    steps: list[InvestigationStep]
    created_at: datetime
