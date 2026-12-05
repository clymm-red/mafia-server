from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities.avatar import AvatarContent


class AvatarRepository(ABC):
    """Порт хранения аватарок пользователей."""

    @abstractmethod
    async def get_avatar(self, user_id: UUID) -> AvatarContent | None: ...

    @abstractmethod
    async def save_avatar(
        self,
        user_id: UUID,
        data: bytes,
        filename: str | None,
        content_type: str | None,
    ) -> bool: ...

    @abstractmethod
    async def delete_avatar(self, user_id: UUID) -> bool: ...
