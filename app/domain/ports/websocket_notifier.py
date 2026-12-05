from abc import ABC, abstractmethod
from enum import StrEnum
from uuid import UUID
from typing import Protocol
from collections.abc import Callable, Awaitable


class ConnectStatus(StrEnum):
    """Результат подключения пользователя к комнате."""

    NEW = "new"
    RECONNECTED = "reconnected"
    REPLACED = "replaced"


class WebSocketTransport(Protocol):
    """Минимальный транспорт WebSocket, нужный прикладному слою."""

    async def accept(self, subprotocol: str | None = None) -> None: ...

    async def close(
        self, code: int = 1000, reason: str | None = None
    ) -> None: ...

    async def send_text(self, data: str) -> None: ...


class WebSocketConnection(Protocol):
    """Состояние подключения, которое читает прикладной слой."""

    is_disconnected: bool


class WebSocketNotifier(ABC):
    """Порт управления подключениями и отправки уведомлений."""

    @abstractmethod
    async def get_room_connection(
        self, room_id: str, user_id: UUID
    ) -> WebSocketConnection | None: ...

    @abstractmethod
    async def connect(
        self,
        websocket: WebSocketTransport,
        room_id: str,
        user_id: UUID,
        subprotocol: str | None = None,
    ) -> ConnectStatus: ...

    @abstractmethod
    async def handle_disconnect(
        self,
        room_id: str,
        user_id: UUID,
        websocket: WebSocketTransport | None = None,
    ) -> WebSocketConnection | None: ...

    @abstractmethod
    async def disconnect(self, room_id: str, user_id: UUID) -> None: ...

    @abstractmethod
    async def set_callback(
        self,
        room_id: str,
        user_id: UUID,
        callback: Callable[[str, UUID], Awaitable[None]],
    ) -> None: ...

    @abstractmethod
    async def clear_last_action_request_event(
        self, room_id: str, user_id: UUID
    ) -> None: ...
