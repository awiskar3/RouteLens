from collections import Counter

from fastapi import APIRouter

from app.schemas.common import DataSource
from app.schemas.topology import TopologyEdge, TopologyNode, TopologyResponse
from app.services.events import demo_events

router = APIRouter(prefix="/api/v1/topology", tags=["topology"])


@router.get("", response_model=TopologyResponse)
async def topology() -> TopologyResponse:
    edge_counts: Counter[tuple[int, int]] = Counter()
    for event in demo_events():
        if event.as_path:
            edge_counts.update(zip(event.as_path, event.as_path[1:]))
    asns = sorted({asn for edge in edge_counts for asn in edge})
    return TopologyResponse(nodes=[TopologyNode(id=str(asn), label=f"AS{asn}") for asn in asns], edges=[TopologyEdge(id=f"{source}-{target}", source=str(source), target=str(target), observations=count) for (source, target), count in edge_counts.items()], source=DataSource.demo)
