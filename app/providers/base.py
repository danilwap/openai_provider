import abc
from typing import AsyncIterator


class BaseProvider(abc.ABC):
    @abc.abstractmethod
    async def stream_answer(self, prompt: str) -> AsyncIterator[str]:
        """Вернёт асинхронный итератор по чанкам текста."""
        ...