from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities import User


class BotRepository(ABC):
    """Порт хранения виртуальных игроков-ботов."""

    @abstractmethod
    async def save_bot(self, user: User) -> None: ...

    @abstractmethod
    async def get_bot_by_id(self, bot_id: UUID) -> User | None: ...
