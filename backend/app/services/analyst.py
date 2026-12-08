import re
import json
from datetime import datetime, timezone
from uuid import uuid4

from httpx import HTTPError

from app.core.config import Settings
from app.integrations.llm import ProviderError, provider_for
from app.schemas.investigations import InvestigationResponse, InvestigationStep
from app.services.asns import demo_asn_search
from app.services.events import demo_events
from app.services.prefixes import demo_prefix_search


def extract_resource(question: str) -> tuple[str, str] | None:
    prefix = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?\b|\b[0-9a-f:]+/[0-9]{1,3}\b", question, re.IGNORECASE)
    if prefix: return "prefix", prefix.group(0)
    asn = re.search(r"\bAS?\s*(\d{1,10})\b", question, re.IGNORECASE)
    if asn: return "asn", f"AS{asn.group(1)}"
    return None


def investigate(question: str, settings: Settings) -> InvestigationResponse:
    resource = extract_resource(question)
    now = datetime.now(timezone.utc)
    investigation_id = uuid4()
    if resource is None:
        return InvestigationResponse(id=investigation_id, question=question, status="unsupported", answer="I can investigate a prefix, IP address, or ASN when you include one in the question.", steps=[], created_at=now)
    kind, value = resource
    if kind == "prefix":
        prefix = demo_prefix_search(value, settings.demo_mode)
        events = demo_events()
        steps = [InvestigationStep(tool_name="get_prefix_information", status="completed", arguments={"prefix": value}, evidence=prefix.model_dump(mode="json")), InvestigationStep(tool_name="get_recent_bgp_events", status="completed", arguments={"prefix": value}, evidence={"events": [event.model_dump(mode="json") for event in events if event.prefix == prefix.normalized_query]})]
        if prefix.results:
            result = prefix.results[0]
            answer = f"{result.prefix} is currently marked {result.visibility} in {result.source} data, with observed origin(s) {', '.join(f'AS{asn}' for asn in result.origin_asns) or 'none'}. This is an evidence summary; it does not establish that any unusual change is a hijack."
        else:
            answer = f"No observation was found for normalized resource {prefix.normalized_query} in the selected dataset."
    else:
        asn = demo_asn_search(value, settings.demo_mode)
        steps = [InvestigationStep(tool_name="get_asn_information", status="completed", arguments={"asn": value}, evidence=asn.model_dump(mode="json"))]
        answer = f"{value} is {asn.results[0].name if asn.results else 'not present in the selected demo dataset'}. Any relationship claims require observed AS-path evidence."
    return InvestigationResponse(id=investigation_id, question=question, status="completed", answer=answer, steps=steps, created_at=now)


async def investigate_async(question: str, settings: Settings) -> InvestigationResponse:
    result = investigate(question, settings)
    provider = provider_for(settings.ai_provider, settings.openai_api_key, settings.anthropic_api_key)
    if provider is None or result.status != "completed":
        return result
    try:
        result.answer = await provider.synthesize(question, json.dumps([step.model_dump(mode="json") for step in result.steps]))
    except (ProviderError, TimeoutError, HTTPError, KeyError, IndexError):
        # The deterministic evidence summary remains available when the provider is unavailable.
        pass
    return result
