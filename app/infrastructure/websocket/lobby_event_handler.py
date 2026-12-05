from uuid import UUID
from typing import assert_never

from domain.ports import RoomTokenRepository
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
from infrastructure.websocket.messages.lobby.mapper import (
    to_lobby_message,
)


logger = get_logger(f"{__name__}.LobbyWebSocketEventHandler")


class LobbyWebSocketEventHandler:
    """Рассылает доменные события лобби участникам комнаты."""

    def __init__(
        self,
        websocket_manager: WebSocketManager,
        room_token_repository: RoomTokenRepository,
    ) -> None:
        self._websocket_manager = websocket_manager
        self._room_token_repository = room_token_repository

    async def handle(self, event: LobbyDomainEvent) -> None:
        message = to_lobby_message(event)

        match event:
            case UserJoinedEvent(lobby_id=lobby_id):
                logger.debug(f"user_joined {lobby_id} {event.user.id}")
                await self._websocket_manager.send_broadcast(message, lobby_id)
            case UserConnectedEvent(lobby_id=lobby_id):
                logger.debug(f"user_connected {lobby_id} {event.user.id}")
                await self._websocket_manager.send_broadcast(message, lobby_id)
            case UserDisconnectedEvent(lobby_id=lobby_id, user=user):
                logger.debug(f"user_disconnected {lobby_id} {user.id}")
                await self._websocket_manager.send_broadcast(
                    message, lobby_id, exclude={user.id}
                )
            case UserLeftEvent(lobby_id=lobby_id, user=user):
                logger.debug(f"user_left {lobby_id} {user.id}")
                await self._delete_user_token(user.id)
                await self._websocket_manager.remove_connection(
                    lobby_id, user.id
                )
                await self._websocket_manager.send_broadcast(message, lobby_id)
            case UserKickedEvent(lobby_id=lobby_id, user=user):
                logger.debug(f"user_kicked {lobby_id} {user.id}")
                await self._websocket_manager.send_broadcast(message, lobby_id)
                await self._delete_user_token(user.id)
                await self._websocket_manager.remove_connection(
                    lobby_id, user.id
                )
            case LobbyDeletedEvent(lobby_id=lobby_id):
                logger.debug(f"lobby_deleted {lobby_id}")
                await self._websocket_manager.send_broadcast(message, lobby_id)
                await self._delete_room_tokens(lobby_id)
                await self._websocket_manager.delete_all_connections(lobby_id)
            case GameStartedEvent(lobby_id=lobby_id):
                logger.debug(f"game_started {lobby_id}")
                await self._websocket_manager.send_broadcast(message, lobby_id)
            case _ as unreachable:
                assert_never(unreachable)

    async def _delete_user_token(self, user_id: UUID) -> None:
        await self._room_token_repository.delete(user_id)

    async def _delete_room_tokens(self, room_id: str) -> None:
        await self._room_token_repository.delete_for_room(room_id)
