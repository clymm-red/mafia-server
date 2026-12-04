from uuid import UUID

from domain.enums import GameAction
from domain.exceptions import GameParticipantNotFoundException
from infrastructure.logger import get_logger
from infrastructure.websocket import WebSocketManager
from application.services.game_service import GameService
from application.services.game_manager_service import GameManagerService


logger = get_logger(f"{__name__}.LeaveGameUseCase")


class LeaveGameUseCase:
    def __init__(
        self,
        game_service: GameService,
        game_manager: GameManagerService,
        websocket_manager: WebSocketManager,
    ):
        self._game_service = game_service
        self._game_manager = game_manager
        self._websocket_manager = websocket_manager

    async def execute(self, game_id: str, user_id: UUID) -> None:
        """
        Выходит из игры и закрывает WebSocket-соединение.

        Raises:
            RoomNotFoundException: игра не найдена
            GameParticipantNotFoundException: игрок не в игре
        """
        logger.debug("LeaveGameUseCase.execute")

        game = await self._game_service.get_game_by_id(game_id)

        if not any(player.user.id == user_id for player in game.players):
            raise GameParticipantNotFoundException(
                context_id=game_id, user_id=str(user_id)
            )

        await self._game_manager.set_event(
            game_id, f"{GameAction.LEAVE}|{user_id}"
        )
        await self._websocket_manager.disconnect(game_id, user_id)
