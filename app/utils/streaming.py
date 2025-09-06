from typing import AsyncIterator

async def to_plain_text(provider_stream: AsyncIterator[str]) -> str:
    """Собрать все чанки в строку (для REST-эндпойнта)."""
    parts = []
    async for chunk in provider_stream:
        parts.append(chunk)
    return "".join(parts)