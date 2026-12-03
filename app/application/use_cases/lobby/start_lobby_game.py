from uuid import UUID

from application.dto import StartLobbyGameResult
from domain.exceptions import (
    RoomNotFoundException,
    LobbyNotReadyException,
    NotLobbyAdminException,
)
from domain.value_objects import RoleSet
from infrastructure.logger import get_logger
from infrastructure.websocket import WebSocketManager
from application.services.game_service import GameService
from infrastructure.redis.repositories import LobbyRepository
from application.services.game_manager_service import GameManagerService


logger = get_logger(f"{__name__}.StartLobbyGameUseCase")


class StartLobbyGameUseCase:
    def __init__(
        self,
        lobby_repository: LobbyRepository,
        game_service: GameService,
        game_manager: GameManagerService,
        websocket_manager: WebSocketManager,
    ):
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
            RoomNotFoundException: лобби не найдено
            NotLobbyAdminException: запускает не админ
            LobbyNotReadyException: не все участники подключены к WebSocket
        """
        logger.debug("StartLobbyGameUseCase.execute")

        lobby = await self._lobby_repository.get_lobby_by_id(lobby_id)
        if lobby is None:
            raise RoomNotFoundException(context_id=lobby_id)

        if lobby.admin.id != user_id:
            raise NotLobbyAdminException(
                "Только создатель лобби может начать игру",
                context_id=lobby_id,
                user_id=str(user_id),
            )

        for participant in lobby.participants:
            connection = await self._websocket_manager.get_room_connection(
                lobby_id, participant.id
            )
            if connection is None or connection.is_disconnected:
                raise LobbyNotReadyException(context_id=lobby_id)

        game = await self._game_service.create_game_from_lobby(lobby, role_set)
        await self._game_manager.start_game(game)

        return StartLobbyGameResult(game_id=game.id)
