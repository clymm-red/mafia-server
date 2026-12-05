from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities import User


class UserRepository(ABC):
    """Порт хранения пользователей."""

    @abstractmethod
    async def get_user_by_id(self, user_id: UUID) -> User | None: ...

    @abstractmethod
    async def get_user_by_username(self, username: str) -> User | None: ...

    @abstractmethod
    async def create_user(self, user: User) -> User: ...
