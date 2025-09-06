# app/providers/openai_provider.py
import os
import asyncio
from typing import AsyncIterator
from openai import AsyncOpenAI
from .base import BaseProvider

class OpenAIProvider(BaseProvider):
    def __init__(self):
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set")
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

    async def stream_answer(self, prompt: str) -> AsyncIterator[str]:
        async with self.client.responses.stream(
            model=self.model,
            input=prompt,                       # <-- просто строка
        ) as stream:
            async for event in stream:
                if event.type == "response.output_text.delta":
                    yield event.delta
                elif event.type == "response.completed":
                    break
                elif event.type == "error":
                    yield f"\n[error] {event.error}"
                    break
        await asyncio.sleep(0.01)
