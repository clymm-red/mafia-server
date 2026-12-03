from uuid import UUID

from dishka import FromDishka

from infrastructure.logger import get_logger
from infrastructure.websocket import WebSocketManager
from infrastructure.websocket.messages import (
    UserLeft,
    UserJoined,
    UserKicked,
    LobbyDeleted,
    UserConnected,
    UserDisconnected,
)


logger = get_logger(f"{__name__}.LobbyNotificationService")


class LobbyNotificationService:
    """
    Рассылает события лобби участникам комнаты.

    Сервис не меняет состояние лобби: решение о событии принимает
    вызывающий слой, здесь только формирование и отправка сообщений.
    """

    def __init__(self, websocket_manager: FromDishka[WebSocketManager]):
        self._websocket_manager = websocket_manager

    async def user_joined(self, room_id: str, user_id: UUID, name: str) -> None:
        logger.debug(f"user_joined {room_id} {user_id}")
        await self._websocket_manager.send_broadcast(
            UserJoined.create(id=user_id, name=name),
            room_id,
        )

    async def user_connected(
        self, room_id: str, user_id: UUID, name: str
    ) -> None:
        logger.debug(f"user_connected {room_id} {user_id}")
        await self._websocket_manager.send_broadcast(
            UserConnected.create(id=user_id, name=name),
            room_id,
        )

    async def user_disconnected(
        self, room_id: str, user_id: UUID, name: str
    ) -> None:
        logger.debug(f"user_disconnected {room_id} {user_id}")
        await self._websocket_manager.send_broadcast(
            UserDisconnected.create(id=user_id, name=name),
            room_id,
            exclude={user_id},
        )

    async def user_left(self, room_id: str, user_id: UUID, name: str) -> None:
        logger.debug(f"user_left {room_id} {user_id}")
        await self._websocket_manager.remove_connection(room_id, user_id)
        await self._websocket_manager.send_broadcast(
            UserLeft.create(id=user_id, name=name),
            room_id,
        )

    async def user_kicked(self, room_id: str, user_id: UUID) -> None:
        logger.debug(f"user_kicked {room_id} {user_id}")
        await self._websocket_manager.send_broadcast(
            UserKicked.create(user_id=user_id),
            room_id,
        )
        await self._websocket_manager.remove_connection(room_id, user_id)

    async def lobby_deleted(self, room_id: str) -> None:
        logger.debug(f"lobby_deleted {room_id}")
        await self._websocket_manager.send_broadcast(
            LobbyDeleted.create(id=room_id),
            room_id,
        )
        await self._websocket_manager.delete_all_connections(room_id)
