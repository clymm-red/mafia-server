from typing import cast

from domain.ports import EventBus
from domain.events import (
    GAME_EVENT_TYPES,
    DomainEvent,
    UserLeftEvent,
    GameDomainEvent,
    UserJoinedEvent,
    UserKickedEvent,
    GameStartedEvent,
    LobbyDeletedEvent,
    UserConnectedEvent,
    UserDisconnectedEvent,
)
from infrastructure.logger import get_logger
from infrastructure.exceptions import WebSocketException
from infrastructure.websocket.game_event_handler import (
    GameWebSocketEventHandler,
)
from infrastructure.websocket.lobby_event_handler import (
    LobbyWebSocketEventHandler,
)


logger = get_logger(f"{__name__}.WebSocketEventBus")


class WebSocketEventBus(EventBus):
    """Маршрутизирует доменные события в WebSocket-обработчики."""

    def __init__(
        self,
        lobby_event_handler: LobbyWebSocketEventHandler,
        game_event_handler: GameWebSocketEventHandler,
    ):
        self._lobby_event_handler = lobby_event_handler
        self._game_event_handler = game_event_handler

    async def publish(self, event: DomainEvent) -> None:
        match event:
            case (
                UserJoinedEvent()
                | UserLeftEvent()
                | UserKickedEvent()
                | UserConnectedEvent()
                | UserDisconnectedEvent()
                | LobbyDeletedEvent()
                | GameStartedEvent()
            ):
                await self._lobby_event_handler.handle(event)
            case _ if isinstance(event, GAME_EVENT_TYPES):
                await self._game_event_handler.handle(
                    cast(GameDomainEvent, event)
                )
            case _ as unknown:
                logger.error(
                    f"Нет обработчика для события {type(unknown).__name__}"
                )
                raise WebSocketException(
                    f"Нет обработчика для события {type(unknown).__name__}"
                )
