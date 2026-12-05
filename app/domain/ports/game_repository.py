from abc import ABC, abstractmethod

from domain.entities import Game, Player


class GameRepository(ABC):
    """Порт хранения игр."""

    @abstractmethod
    async def get_game_by_id(self, game_id: str) -> Game | None: ...

    @abstractmethod
    async def create_game(self, game: Game) -> None: ...

    @abstractmethod
    async def save_game(self, game: Game) -> Game: ...

    @abstractmethod
    async def remove_player(
        self, game_id: str, player_user_id: str
    ) -> bool: ...

    @abstractmethod
    async def delete_game(self, game_id: str) -> bool: ...

    @abstractmethod
    async def get_player_by_user_id(self, player_user_id: str) -> Player: ...
