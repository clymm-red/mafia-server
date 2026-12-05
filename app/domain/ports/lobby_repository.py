from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities import Lobby


class LobbyRepository(ABC):
    """Порт хранения лобби."""

    @abstractmethod
    async def create_lobby(
        self, admin_id: UUID, max_players: int = 10
    ) -> Lobby: ...

    @abstractmethod
    async def get_lobby_by_id(self, lobby_id: str) -> Lobby | None: ...

    @abstractmethod
    async def get_all(self) -> list[Lobby | None]: ...

    @abstractmethod
    async def add_participant(
        self, lobby_id: str, user_id: UUID
    ) -> tuple[Lobby, bool]: ...

    @abstractmethod
    async def remove_participant(
        self, lobby_id: str, user_id: UUID
    ) -> bool: ...

    @abstractmethod
    async def delete_lobby(self, lobby_id: str) -> None: ...

    @abstractmethod
    async def prepare_for_game(self, lobby_id: str) -> None: ...

    @abstractmethod
    async def update_lobby_max_players(
        self, lobby_id: str, max_players: int
    ) -> None: ...

    @abstractmethod
    async def get_user_active_lobby(self, user_id: UUID) -> Lobby | None: ...

    @abstractmethod
    async def get_user_active_room_id(self, user_id: UUID) -> str | None: ...
