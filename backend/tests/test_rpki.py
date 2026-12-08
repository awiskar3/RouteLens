from app.services.rpki import demo_rpki


def test_demo_rpki_is_explicitly_unknown() -> None:
    result = demo_rpki("103.1.0.0/16", "AS6453")
    assert result.status == "unknown"
    assert result.source == "demo"
