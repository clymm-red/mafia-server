from abc import ABC, abstractmethod


class BotLLMClient(ABC):
    """Порт языковой модели для принятия решений ботами."""

    @abstractmethod
    async def complete(
        self, system_prompt: str, user_prompt: str
    ) -> str | None: ...
