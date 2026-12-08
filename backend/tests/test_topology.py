import asyncio

from app.api.topology import topology


def test_demo_topology_is_derived_from_multiple_paths() -> None:
    graph = asyncio.run(topology())
    assert graph.source == "demo"
    assert len(graph.nodes) >= 10
    assert len(graph.edges) >= 7
