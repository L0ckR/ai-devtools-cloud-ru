"""Client wrapper for calling Cloud.ru Evolution Foundation Model via OpenAI SDK."""
from __future__ import annotations

from typing import List, Sequence

from openai import OpenAI


class LLMClient:
    """Lightweight helper around :class:`openai.OpenAI` for chats and embeddings."""

    def __init__(self, api_key: str, base_url: str) -> None:
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def generate_cases(
        self,
        prompt: str,
        model: str = "ai-sage/GigaChat3-10B-A1.8B",
        max_tokens: int = 2500,
        temperature: float = 0.5,
        top_p: float = 0.95,
    ) -> str:
        """Generate manual or automation cases from a prepared prompt."""

        response = self.client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
        )
        return response.choices[0].message.content if response.choices else ""

    def embed(
        self,
        texts: Sequence[str],
        model: str = "Qwen/Qwen3-Embedding-0.6B",
    ) -> List[Sequence[float]]:
        """Calculate embeddings for a batch of requirement strings."""

        response = self.client.embeddings.create(model=model, input=list(texts))
        return [item.embedding for item in response.data]
