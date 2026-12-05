from domain.events import GameDomainEvent
from infrastructure.logger import get_logger
from infrastructure.websocket.websocket_manager import WebSocketManager
from infrastructure.websocket.messages.game.mapper import to_game_message


logger = get_logger(f"{__name__}.GameWebSocketEventHandler")


class GameWebSocketEventHandler:
    """Рассылает доменные события игры участникам комнаты."""

    def __init__(self, websocket_manager: WebSocketManager) -> None:
        self._websocket_manager = websocket_manager

    async def handle(self, event: GameDomainEvent) -> None:
        message = to_game_message(event)

        if event.recipients is None:
            logger.debug(f"{type(event).__name__} {event.game_id}")
            await self._websocket_manager.send_broadcast(message, event.game_id)
        else:
            logger.debug(
                f"{type(event).__name__} {event.game_id} -> {event.recipients}"
            )
            await self._websocket_manager.send_to_many(
                message, event.game_id, event.recipients
            )
