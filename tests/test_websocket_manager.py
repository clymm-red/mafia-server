"""Юнит-тесты менеджера WebSocket-подключений.

Менеджер не должен быть process-wide синглтоном: жизненным циклом
управляет DI-контейнер, а состояние не переживает его пересоздание.
"""

import asyncio
from uuid import uuid4
from typing import cast

from fastapi import WebSocket

from infrastructure.websocket import WebSocketManager
from infrastructure.websocket.messages import OutgoingMessage
from infrastructure.websocket.room_connection import RoomConnection


class FakeWebSocket:
    def __init__(self, error: Exception | None = None) -> None:
        self.closed = False
        self.reason: str | None = None
        self._error = error

    async def close(self, code: int = 1000, reason: str | None = None) -> None:
        if self._error is not None:
            raise self._error
        self.closed = True
        self.reason = reason


def _add_connection(
    manager: WebSocketManager,
    room_id: str,
    websocket: FakeWebSocket,
) -> RoomConnection:
    connection = RoomConnection(
        cast("WebSocket", websocket),
        asyncio.Queue[OutgoingMessage](),
    )
    manager.active_connections.setdefault(room_id, {})[uuid4()] = connection
    return connection


def test_manager_instances_do_not_share_state() -> None:
    first = WebSocketManager()
    second = WebSocketManager()

    assert first is not second

    _add_connection(first, "room", FakeWebSocket())

    assert "room" in first.active_connections
    assert second.active_connections == {}


def test_close_all_closes_every_connection() -> None:
    manager = WebSocketManager()
    first = FakeWebSocket()
    second = FakeWebSocket()
    _add_connection(manager, "room-1", first)
    _add_connection(manager, "room-1", second)
    _add_connection(manager, "room-2", FakeWebSocket())

    asyncio.run(manager.close_all(reason="shutdown"))

    assert first.closed is True
    assert second.closed is True
    assert first.reason == "shutdown"
    assert manager.active_connections == {}


def test_close_all_continues_after_close_error() -> None:
    manager = WebSocketManager()
    broken = FakeWebSocket(error=RuntimeError("already closed"))
    healthy = FakeWebSocket()
    _add_connection(manager, "room", broken)
    _add_connection(manager, "room", healthy)

    asyncio.run(manager.close_all())

    assert healthy.closed is True
    assert manager.active_connections == {}


def test_delete_all_connections_closes_room() -> None:
    manager = WebSocketManager()
    socket = FakeWebSocket()
    _add_connection(manager, "room", socket)

    asyncio.run(manager.delete_all_connections("room"))

    assert socket.closed is True
    assert "room" not in manager.active_connections


def test_delete_all_connections_ignores_unknown_room() -> None:
    manager = WebSocketManager()

    asyncio.run(manager.delete_all_connections("unknown"))

    assert manager.active_connections == {}
