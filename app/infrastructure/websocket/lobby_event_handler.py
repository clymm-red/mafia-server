from typing import assert_never

from domain.events import (
    UserLeftEvent,
    UserJoinedEvent,
    UserKickedEvent,
    GameStartedEvent,
    LobbyDomainEvent,
    LobbyDeletedEvent,
    UserConnectedEvent,
    UserDisconnectedEvent,
)
from infrastructure.logger import get_logger
from infrastructure.websocket.websocket_manager import WebSocketManager
from infrastructure.websocket.messages.lobby.outgoing.mapper import (
    to_outgoing_message,
)


logger = get_logger(f"{__name__}.LobbyWebSocketEventHandler")


class LobbyWebSocketEventHandler:
    """Рассылает доменные события лобби участникам комнаты."""

    def __init__(self, websocket_manager: WebSocketManager):
        self._websocket_manager = websocket_manager

    async def handle(self, event: LobbyDomainEvent) -> None:
        message = to_outgoing_message(event)

        match event:
            case UserJoinedEvent(lobby_id=lobby_id):
                logger.debug(f"user_joined {lobby_id} {event.user_id}")
                await self._websocket_manager.send_broadcast(message, lobby_id)
            case UserConnectedEvent(lobby_id=lobby_id):
                logger.debug(f"user_connected {lobby_id} {event.user_id}")
                await self._websocket_manager.send_broadcast(message, lobby_id)
            case UserDisconnectedEvent(lobby_id=lobby_id, user_id=user_id):
                logger.debug(f"user_disconnected {lobby_id} {user_id}")
                await self._websocket_manager.send_broadcast(
                    message, lobby_id, exclude={user_id}
                )
            case UserLeftEvent(lobby_id=lobby_id, user_id=user_id):
                logger.debug(f"user_left {lobby_id} {user_id}")
                await self._websocket_manager.remove_connection(
                    lobby_id, user_id
                )
                await self._websocket_manager.send_broadcast(message, lobby_id)
            case UserKickedEvent(lobby_id=lobby_id, user_id=user_id):
                logger.debug(f"user_kicked {lobby_id} {user_id}")
                await self._websocket_manager.send_broadcast(message, lobby_id)
                await self._websocket_manager.remove_connection(
                    lobby_id, user_id
                )
            case LobbyDeletedEvent(lobby_id=lobby_id):
                logger.debug(f"lobby_deleted {lobby_id}")
                await self._websocket_manager.send_broadcast(message, lobby_id)
                await self._websocket_manager.delete_all_connections(lobby_id)
            case GameStartedEvent(lobby_id=lobby_id):
                logger.debug(f"game_started {lobby_id}")
                await self._websocket_manager.send_broadcast(message, lobby_id)
            case _ as unreachable:
                assert_never(unreachable)
