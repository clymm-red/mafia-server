from fastapi import WebSocket

from domain.ports import EventBus
from domain.events import UserConnectedEvent, UserDisconnectedEvent
from application.dto import AuthenticatedUserDTO
from domain.value_objects import UserRef, Username
from infrastructure.logger import get_logger
from infrastructure.websocket import WebSocketManager
from application.services.user_service import UserService


logger = get_logger(f"{__name__}.RoomWebSocketService")


class RoomWebSocketService:
    def __init__(
        self,
        websocket_manager: WebSocketManager,
        user_service: UserService,
        event_bus: EventBus,
    ):
        self._websocket_manager = websocket_manager
        self._user_service = user_service
        self._event_bus = event_bus

    async def subscribe_room_webscoket(
        self,
        room_id: str,
        current_user: AuthenticatedUserDTO,
        websocket: WebSocket,
    ) -> bool:
        """
        Подключает пользователя к комнате.

        Returns:
            bool: True, если пользователь состоит в комнате и подключён
        """
        logger.debug("subscribe_room_webscoket")

        user_joined_room = await self._user_service.get_user_joined_room(
            current_user.id
        )
        if not user_joined_room or user_joined_room.room_id != room_id:
            logger.warning(
                f"User {current_user.id} не состоит в комнате {room_id}"
            )
            await websocket.close(
                code=4403,
                reason="Пользователь не состоит в этой комнате",
            )
            return False

        await self._websocket_manager.connect(
            websocket, room_id, current_user.id
        )

        await self._event_bus.publish(
            UserConnectedEvent(
                lobby_id=room_id,
                user=UserRef(
                    id=current_user.id,
                    username=Username(current_user.username),
                ),
            )
        )

        return True

    async def unsubscribe_room_webscoket(
        self, room_id: str, current_user: AuthenticatedUserDTO
    ):
        logger.debug("unsubscribe_room_webscoket")

        connection = await self._websocket_manager.handle_disconnect(
            room_id, current_user.id
        )
        if not connection:
            logger.debug("Соединение уже удалено, событие не рассылается")
            return

        await self._event_bus.publish(
            UserDisconnectedEvent(
                lobby_id=room_id,
                user=UserRef(
                    id=current_user.id,
                    username=Username(current_user.username),
                ),
            )
        )
