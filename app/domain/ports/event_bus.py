from abc import ABC, abstractmethod

from domain.events import DomainEvent


class EventBus(ABC):
    """Порт публикации доменных событий."""

    @abstractmethod
    async def publish(self, event: DomainEvent) -> None: ...
