from fastapi import WebSocket

from domain.ports import EventBus
from domain.events import UserConnectedEvent, UserDisconnectedEvent
from application.dto import RoomSessionDTO
from domain.value_objects import UserRef, Username
from infrastructure.logger import get_logger
from infrastructure.websocket import ConnectStatus, WebSocketManager


logger = get_logger(f"{__name__}.RoomWebSocketService")


class RoomWebSocketService:
    def __init__(
        self,
        websocket_manager: WebSocketManager,
        event_bus: EventBus,
    ):
        self._websocket_manager = websocket_manager
        self._event_bus = event_bus

    async def subscribe_room_webscoket(
        self,
        room_id: str,
        session: RoomSessionDTO,
        websocket: WebSocket,
        subprotocol: str | None = None,
    ) -> ConnectStatus:
        """Подключает пользователя к комнате.

        Членство в комнате уже проверено при аутентификации room-токена.
        При вытеснении старой вкладки presence-события не рассылаются.
        """
        logger.debug("subscribe_room_webscoket")

        status = await self._websocket_manager.connect(
            websocket,
            room_id,
            session.user_id,
            subprotocol=subprotocol,
        )

        if status is not ConnectStatus.REPLACED:
            await self._event_bus.publish(
                UserConnectedEvent(
                    lobby_id=room_id,
                    user=UserRef(
                        id=session.user_id,
                        username=Username(session.username),
                    ),
                )
            )

        return status

    async def unsubscribe_room_webscoket(
        self,
        room_id: str,
        session: RoomSessionDTO,
        websocket: WebSocket,
    ):
        logger.debug("unsubscribe_room_webscoket")

        connection = await self._websocket_manager.handle_disconnect(
            room_id,
            session.user_id,
            websocket,
        )
        if not connection:
            logger.debug("Соединение уже заменено, событие не рассылается")
            return

        await self._event_bus.publish(
            UserDisconnectedEvent(
                lobby_id=room_id,
                user=UserRef(
                    id=session.user_id,
                    username=Username(session.username),
                ),
            )
        )
