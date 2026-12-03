from dishka import FromDishka
from fastapi import WebSocket

from domain.enums import Topic
from domain.ports import EventBus
from domain.events import UserConnectedEvent, UserDisconnectedEvent
from domain.exceptions import DomainException
from infrastructure.logger import get_logger
from infrastructure.websocket import WebSocketManager
from presentation.http.v1.requests import CurrentUser
from application.ws_message_handlers import GameWSMessageHandler
from application.services.user_service import UserService
from infrastructure.websocket.messages.incoming_message import IncomingMessage


logger = get_logger(f"{__name__}.RoomWebSocketService")


class RoomWebSocketService:
    def __init__(
        self,
        websocket_manager: FromDishka[WebSocketManager],
        game_websocket_handler: FromDishka[GameWSMessageHandler],
        user_service: FromDishka[UserService],
        event_bus: FromDishka[EventBus],
    ):
        self._websocket_manager = websocket_manager
        self._game_handler = game_websocket_handler
        self._user_service = user_service
        self._event_bus = event_bus

    async def subscribe_room_webscoket(
        self, room_id: str, current_user: CurrentUser, websocket: WebSocket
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
                user_id=current_user.id,
                username=current_user.username,
            )
        )

        return True

    async def unsubscribe_room_webscoket(
        self, room_id: str, current_user: CurrentUser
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
                user_id=current_user.id,
                username=current_user.username,
            )
        )

    async def handle_message(
        self,
        message: IncomingMessage,
        user: CurrentUser,
    ):
        logger.debug("handle_message")

        match message.topic:
            case Topic.GAME:
                game_message = message.to_game_message()
                await self._game_handler.handle_message(game_message, user)
            case Topic.LOBBY:
                raise DomainException(
                    Topic.LOBBY,
                    "Действия лобби выполняются через HTTP",
                )
