from abc import ABC, abstractmethod


class LLMClient(ABC):
    """Порт клиента языковой модели."""

    @abstractmethod
    async def generate_text(
        self,
        game_event: str,
        example: str,
        extra_data: dict[str, str] | None = None,
    ) -> str | None: ...
