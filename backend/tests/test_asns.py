import pytest
from fastapi import HTTPException

from app.services.asns import demo_asn_search, normalize_asn


def test_normalize_asn() -> None:
    assert normalize_asn("AS13335") == 13335
    assert normalize_asn("15169") == 15169


def test_demo_asn() -> None:
    assert demo_asn_search("AS13335", True).results[0].name == "Cloudflare, Inc."


def test_invalid_asn() -> None:
    with pytest.raises(HTTPException):
        normalize_asn("AS-foo")
