from typing import Protocol

import httpx


class ProviderError(RuntimeError):
    pass


class LlmProvider(Protocol):
    async def synthesize(self, question: str, evidence: str) -> str: ...


class OpenAiProvider:
    def __init__(self, api_key: str, model: str = "gpt-4o-mini") -> None:
        self.api_key = api_key
        self.model = model

    async def synthesize(self, question: str, evidence: str) -> str:
        body = {"model": self.model, "temperature": 0, "messages": [{"role": "system", "content": "You are an evidence-first BGP analyst. Use only the supplied evidence. Say insufficient evidence when the data does not support a conclusion. Never call an unusual route a confirmed hijack without proof."}, {"role": "user", "content": f"Question: {question}\nEvidence JSON:\n{evidence}"}]}
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post("https://api.openai.com/v1/chat/completions", headers={"Authorization": f"Bearer {self.api_key}"}, json=body)
        if response.status_code >= 400:
            raise ProviderError(f"OpenAI provider returned HTTP {response.status_code}")
        payload = response.json()
        return str(payload["choices"][0]["message"]["content"])


class AnthropicProvider:
    def __init__(self, api_key: str, model: str = "claude-3-5-haiku-latest") -> None:
        self.api_key = api_key
        self.model = model

    async def synthesize(self, question: str, evidence: str) -> str:
        body = {"model": self.model, "max_tokens": 800, "temperature": 0, "system": "You are an evidence-first BGP analyst. Use only supplied evidence. Never call an unusual route a confirmed hijack without proof.", "messages": [{"role": "user", "content": f"Question: {question}\nEvidence JSON:\n{evidence}"}]}
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post("https://api.anthropic.com/v1/messages", headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01"}, json=body)
        if response.status_code >= 400:
            raise ProviderError(f"Anthropic provider returned HTTP {response.status_code}")
        payload = response.json()
        return str(payload["content"][0]["text"])


def provider_for(provider: str, openai_key: str | None, anthropic_key: str | None) -> LlmProvider | None:
    if provider == "openai" and openai_key:
        return OpenAiProvider(openai_key)
    if provider == "anthropic" and anthropic_key:
        return AnthropicProvider(anthropic_key)
    return None
