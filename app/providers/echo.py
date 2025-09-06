import asyncio
from typing import AsyncIterator
from .base import BaseProvider

class EchoProvider(BaseProvider):
    async def stream_answer(self, prompt: str) -> AsyncIterator[str]:
        text = f"Echo: {prompt}"
        chunk_size = 8

        for i in range(0, len(text), chunk_size):
            await asyncio.sleep(0.05)
            yield text[i:i+chunk_size]