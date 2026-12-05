from abc import ABC, abstractmethod
from uuid import UUID
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RoomTokenState:
    """Актуальное состояние комнатной сессии пользователя."""

    room_id: str
    jti: str


class RoomTokenRepository(ABC):
    """Хранит идентификатор актуального room-токена пользователя.

    Хранится только ``jti``, а не сам JWT: дампа Redis недостаточно, чтобы
    восстановить подписанный токен.
    """

    @abstractmethod
    async def save(
        self,
        user_id: UUID,
        room_id: str,
        jti: str,
        ttl_seconds: int,
    ) -> None: ...

    @abstractmethod
    async def get(self, user_id: UUID) -> RoomTokenState | None: ...

    @abstractmethod
    async def delete(self, user_id: UUID) -> None: ...

    @abstractmethod
    async def delete_for_room(self, room_id: str) -> None: ...
