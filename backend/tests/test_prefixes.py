import pytest
from fastapi import HTTPException

from app.services.prefixes import demo_prefix_search, normalize_prefix


def test_normalizes_host_ip_to_network() -> None:
    assert str(normalize_prefix("103.1.4.20/16")) == "103.1.0.0/16"


def test_known_demo_prefix_has_explicit_provenance() -> None:
    result = demo_prefix_search("8.8.8.0/24", True)
    assert result.results[0].source == "demo"
    assert result.results[0].origin_asns == [15169]


def test_invalid_prefix_is_rejected() -> None:
    with pytest.raises(HTTPException) as error:
        normalize_prefix("not-a-prefix")
    assert error.value.status_code == 422
