from app.core.config import Settings
from app.services.analyst import investigate


def test_analyst_uses_controlled_tools_without_provider() -> None:
    result = investigate("Investigate 103.1.0.0/16", Settings(demo_mode=True))
    assert result.status == "completed"
    assert {step.tool_name for step in result.steps} == {"get_prefix_information", "get_recent_bgp_events"}
    assert "hijack" in result.answer


def test_analyst_rejects_unsupported_questions() -> None:
    assert investigate("What is the weather?", Settings(demo_mode=True)).status == "unsupported"
