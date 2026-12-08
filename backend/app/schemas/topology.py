from pydantic import BaseModel

from app.schemas.common import DataSource


class TopologyNode(BaseModel):
    id: str
    label: str


class TopologyEdge(BaseModel):
    id: str
    source: str
    target: str
    observations: int


class TopologyResponse(BaseModel):
    nodes: list[TopologyNode]
    edges: list[TopologyEdge]
    source: DataSource
