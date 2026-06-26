"""LLM client wrapper."""
from typing import Optional, List, Dict, Any


class LLMClient:
    """OpenAI LLM client wrapper."""

    def __init__(self, api_key: str, model: str = "gpt-4", temperature: float = 0.7):
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.client = None
        if api_key:
            self._connect()

    def _connect(self):
        try:
            from openai import AsyncOpenAI
        except ImportError as exc:
            raise ImportError(
                "openai is required for LLM generation. Install project requirements first."
            ) from exc
        self.client = AsyncOpenAI(api_key=self.api_key)

    async def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate text using LLM."""
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is not configured")
        if self.client is None:
            self._connect()

        response = await self.client.chat.completions.create(
            model=self.model,
            temperature=self.temperature,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content or ""

    async def generate_with_context(self, prompt: str, context: str, max_tokens: int = 1000) -> str:
        """Generate text with context."""
        full_prompt = (
            "Use the provided context to answer. If the context is insufficient, "
            "say what is missing.\n\n"
            f"Context:\n{context}\n\nQuestion:\n{prompt}"
        )
        return await self.generate(full_prompt, max_tokens=max_tokens)
