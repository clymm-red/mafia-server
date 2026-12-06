from uuid import UUID

from domain.ports import LobbyRepository, WebSocketNotifier
from domain.errors import (
    LobbyNotFoundError,
    LobbyNotReadyError,
    NotLobbyAdminError,
)
from domain.logging import get_logger
from application.dto import StartLobbyGameResult
from domain.value_objects import RoleSet
from application.services.game_service import GameService
from application.services.game_manager_service import GameManagerService


logger = get_logger(f"{__name__}.StartLobbyGameUseCase")


class StartLobbyGameUseCase:
    def __init__(
        self,
        lobby_repository: LobbyRepository,
        game_service: GameService,
        game_manager: GameManagerService,
        websocket_manager: WebSocketNotifier,
    ) -> None:
        self._lobby_repository = lobby_repository
        self._game_service = game_service
        self._game_manager = game_manager
        self._websocket_manager = websocket_manager

    async def execute(
        self, lobby_id: str, user_id: UUID, role_set: RoleSet
    ) -> StartLobbyGameResult:
        """
        Запускает игру из лобби.

        Raises:
            LobbyNotFoundError: лобби не найдено
            NotLobbyAdminError: запускает не админ
            LobbyNotReadyError: не все участники подключены к WebSocket
        """
        logger.debug("StartLobbyGameUseCase.execute")

        lobby = await self._lobby_repository.get_lobby_by_id(lobby_id)
        if lobby is None:
            raise LobbyNotFoundError(lobby_id=lobby_id)

        if lobby.admin.id != user_id:
            raise NotLobbyAdminError(
                lobby_id=lobby_id,
                user_id=str(user_id),
                message="Только создатель лобби может начать игру",
            )

        for participant in lobby.participants:
            if participant.is_bot:
                continue
            connection = await self._websocket_manager.get_room_connection(
                lobby_id, participant.id
            )
            if connection is None or connection.is_disconnected:
                raise LobbyNotReadyError(lobby_id=lobby_id)

        game = await self._game_service.create_game_from_lobby(lobby, role_set)
        await self._game_manager.start_game(game)

        return StartLobbyGameResult(game_id=game.id)
