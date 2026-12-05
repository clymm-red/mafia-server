import asyncio
from uuid import UUID
from collections.abc import Callable, Awaitable

from domain.ports import (
    ConnectStatus,
    WebSocketNotifier,
    WebSocketTransport,
)
from domain.exceptions import WebSocketException
from infrastructure.logger import get_logger
from infrastructure.websocket.messages import (
    WebSocketMessage,
    GameActionRequestedMessage,
)
from infrastructure.websocket.room_connection import RoomConnection


logger = get_logger(f"{__name__}.WebSocketManager")


class WebSocketManager(WebSocketNotifier):
    """
    Хранит активные подключения комнат.

    Жизненным циклом управляет DI-контейнер (`Scope.APP`): отдельный
    экземпляр на контейнер, без глобального состояния на уровне класса.
    """

    def __init__(self) -> None:
        self.active_connections: dict[str, dict[UUID, RoomConnection]] = {}
        """room_id -> {user_id -> websocket}"""

    async def get_room_connection(
        self, room_id: str, user_id: UUID
    ) -> RoomConnection | None:
        logger.debug("get_room_connection")
        room_connections = self.active_connections.get(room_id)
        if not room_connections:
            return None
        connection = room_connections.get(user_id)
        return connection

    async def connect(
        self,
        websocket: WebSocketTransport,
        room_id: str,
        user_id: UUID,
        subprotocol: str | None = None,
    ) -> ConnectStatus:
        logger.debug("connect")

        existing = await self.get_room_connection(room_id, user_id)
        await websocket.accept(subprotocol=subprotocol)

        # первое подключение
        if not existing:
            connection = RoomConnection(websocket, asyncio.Queue())
            if room_id not in self.active_connections:
                self.active_connections[room_id] = {}

            self.active_connections[room_id][user_id] = connection
            return ConnectStatus.NEW

        # повторное подключение или вытеснение старой вкладки
        was_disconnected = existing.is_disconnected
        old_websocket = existing.websocket
        existing.websocket = websocket

        if old_websocket is not websocket:
            try:
                await old_websocket.close(
                    code=4001,
                    reason="Сессия открыта в другой вкладке",
                )
            except Exception as e:
                logger.debug(f"Не удалось закрыть старое соединение: {e}")

        await self.handle_reconnect(existing, room_id, user_id)

        if was_disconnected:
            return ConnectStatus.RECONNECTED
        return ConnectStatus.REPLACED

    async def handle_disconnect(
        self,
        room_id: str,
        user_id: UUID,
        websocket: WebSocketTransport | None = None,
    ) -> RoomConnection | None:
        logger.debug("handle_disconnect")
        connection = await self.get_room_connection(room_id, user_id)
        if not connection:
            logger.warning("handle_disconnect: подключения не существует")
            return None

        # Старое соединение не должно помечать новое как отключённое.
        if websocket is not None and connection.websocket is not websocket:
            logger.debug("handle_disconnect: устаревшее соединение")
            return None

        connection.is_disconnected = True
        return connection

    async def disconnect(self, room_id: str, user_id: UUID) -> None:
        logger.debug("disconnect")
        connection = await self.handle_disconnect(room_id, user_id)
        if connection:
            await connection.websocket.close()

    async def remove_connection(self, room_id: str, user_id: UUID) -> None:
        """
        Удаляет соединение пользователя из комнаты и закрывает WebSocket.

        Используется при явном выходе из лобби, кике и удалении лобби, чтобы
        последующая обработка разрыва соединения не рассылала лишние события.
        """
        logger.debug("remove_connection")
        room_connections = self.active_connections.get(room_id)
        if not room_connections:
            return

        connection = room_connections.pop(user_id, None)
        if not room_connections:
            self.active_connections.pop(room_id, None)

        if connection:
            try:
                await connection.websocket.close()
            except Exception as e:
                logger.error(
                    "Не удалось закрыть соединение пользователя "
                    f"{user_id} в комнате {room_id}: {e}"
                )

    async def delete_all_connections(self, room_id: str) -> None:
        logger.debug("disconnect_all")
        room_connections = self.active_connections.pop(room_id, {})

        for connection in room_connections.values():
            await connection.websocket.close(
                reason="Комната удалена владельцем лобби"
            )

    async def close_all(self, reason: str = "") -> None:
        """Закрывает все соединения и очищает состояние менеджера."""
        logger.debug("close_all")

        for room_id, room_connections in list(self.active_connections.items()):
            for user_id, connection in room_connections.items():
                try:
                    await connection.websocket.close(reason=reason)
                except Exception as e:
                    logger.error(
                        "Не удалось закрыть соединение пользователя "
                        f"{user_id} в комнате {room_id}: {e}"
                    )

        self.active_connections.clear()

    async def send_to_one(
        self, message: WebSocketMessage, room_id: str, user_id: UUID
    ) -> None:
        """
        Отправить событие игроку user_id в комнате room_id
        """
        logger.debug("send_to_one")
        logger.info(
            "\n".join([f"{k}:\t{v}" for k, v in message.model_dump().items()])
        )
        connection = await self.get_room_connection(room_id, user_id)
        if not connection:
            exc = WebSocketException("Подключения не существует")
            logger.error(exc)
            raise exc

        if connection.is_disconnected:
            logger.info("enqueue")
            await connection.message_queue.put(message)
        else:
            logger.info("send")
            await connection.websocket.send_text(message.to_json())

    async def send_to_many(
        self, message: WebSocketMessage, room_id: str, user_ids: list[UUID]
    ) -> None:
        logger.debug("send_to_many")
        for user_id in user_ids:
            await self.send_to_one(message, room_id, user_id)

    async def send_broadcast(
        self,
        message: WebSocketMessage,
        room_id: str,
        exclude: set[UUID] | None = None,
    ) -> None:
        logger.debug("send_broadcast")
        room_connections = self.active_connections.get(room_id)
        if not room_connections:
            logger.debug(f"send_broadcast: нет подключений в комнате {room_id}")
            return

        excluded = exclude or set()
        all_users = [
            user_id for user_id in room_connections if user_id not in excluded
        ]
        logger.debug(all_users)
        await self.send_to_many(message, room_id, all_users)

    async def set_callback(
        self,
        room_id: str,
        user_id: UUID,
        callback: Callable[[str, UUID], Awaitable[None]],
    ) -> None:
        connection = await self.get_room_connection(room_id, user_id)
        if not connection:
            logger.error("Невозможно применить callback к подключению")
            return
        connection.send_state_message = callback
        connection.is_callback_set = True

    async def handle_reconnect(
        self,
        connection: RoomConnection,
        room_id: str,
        user_id: UUID,
    ) -> None:
        if connection.is_callback_set:
            # отправить данные об игре вне очереди
            connection.is_disconnected = False
            await connection.send_state_message(room_id, user_id)
            connection.is_disconnected = True

        while not connection.message_queue.empty():
            message: WebSocketMessage = connection.message_queue.get_nowait()
            # во время отправки события разблокировать получение
            connection.is_disconnected = False
            if not connection.is_callback_set:
                await self.send_to_one(message, room_id, user_id)

            elif isinstance(message, GameActionRequestedMessage):
                connection.last_action_request_event = message

            connection.is_disconnected = True

            connection.message_queue.task_done()

        connection.is_disconnected = False
        if connection.last_action_request_event:
            await self.send_to_one(
                connection.last_action_request_event, room_id, user_id
            )

    async def clear_last_action_request_event(
        self, room_id: str, user_id: UUID
    ) -> None:
        connection = await self.get_room_connection(room_id, user_id)
        if not connection:
            return
        connection.last_action_request_event = None
