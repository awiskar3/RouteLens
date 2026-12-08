from app.services.incidents import detect_moas, detect_origin_change


def test_origin_change_is_evidence_aware() -> None:
    incident = detect_origin_change("103.1.0.0/16", 6453, 13335)
    assert incident is not None
    assert "hijack" in str(incident.evidence)


def test_moas_requires_multiple_unique_origins() -> None:
    assert detect_moas("8.8.8.0/24", [15169, 15169]) is None
    assert detect_moas("8.8.8.0/24", [15169, 6453]) is not None
