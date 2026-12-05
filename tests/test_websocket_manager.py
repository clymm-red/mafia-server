"""Юнит-тесты менеджера WebSocket-подключений.

Менеджер не должен быть process-wide синглтоном: жизненным циклом
управляет DI-контейнер, а состояние не переживает его пересоздание.
"""

import asyncio
from uuid import UUID, uuid4
from typing import cast

from fastapi import WebSocket

from infrastructure.websocket import ConnectStatus, WebSocketManager
from infrastructure.websocket.messages import (
    WebSocketMessage,
    UserConnectedMessage,
)
from infrastructure.websocket.room_connection import RoomConnection


class FakeWebSocket:
    def __init__(self, error: Exception | None = None) -> None:
        self.closed = False
        self.code: int | None = None
        self.reason: str | None = None
        self.accepted = False
        self.subprotocol: str | None = None
        self.sent: list[str] = []
        self._error = error

    async def accept(self, subprotocol: str | None = None) -> None:
        self.accepted = True
        self.subprotocol = subprotocol

    async def close(self, code: int = 1000, reason: str | None = None) -> None:
        if self._error is not None:
            raise self._error
        self.closed = True
        self.code = code
        self.reason = reason

    async def send_text(self, data: str) -> None:
        self.sent.append(data)


def _add_connection(
    manager: WebSocketManager,
    room_id: str,
    websocket: FakeWebSocket,
    user_id: UUID | None = None,
) -> RoomConnection:
    connection = RoomConnection(
        cast("WebSocket", websocket),
        asyncio.Queue[WebSocketMessage](),
    )
    manager.active_connections.setdefault(room_id, {})[user_id or uuid4()] = (
        connection
    )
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


def test_remove_connection_closes_and_forgets_user() -> None:
    manager = WebSocketManager()
    socket = FakeWebSocket()
    user_id = uuid4()
    _add_connection(manager, "room", socket, user_id)

    asyncio.run(manager.remove_connection("room", user_id))

    assert socket.closed is True
    assert manager.active_connections == {}


def test_remove_connection_keeps_other_users() -> None:
    manager = WebSocketManager()
    leaving_socket = FakeWebSocket()
    staying_socket = FakeWebSocket()
    leaving_id = uuid4()
    staying_id = uuid4()
    _add_connection(manager, "room", leaving_socket, leaving_id)
    _add_connection(manager, "room", staying_socket, staying_id)

    asyncio.run(manager.remove_connection("room", leaving_id))

    assert leaving_socket.closed is True
    assert staying_socket.closed is False
    assert list(manager.active_connections["room"]) == [staying_id]


def test_remove_connection_forgets_user_when_close_fails() -> None:
    manager = WebSocketManager()
    socket = FakeWebSocket(error=RuntimeError("already closed"))
    user_id = uuid4()
    _add_connection(manager, "room", socket, user_id)

    asyncio.run(manager.remove_connection("room", user_id))

    assert manager.active_connections == {}


def test_remove_connection_ignores_unknown_user() -> None:
    manager = WebSocketManager()
    socket = FakeWebSocket()
    user_id = uuid4()
    _add_connection(manager, "room", socket, user_id)

    asyncio.run(manager.remove_connection("room", uuid4()))

    assert socket.closed is False
    assert user_id in manager.active_connections["room"]


def test_send_broadcast_excludes_users() -> None:
    manager = WebSocketManager()
    first_socket = FakeWebSocket()
    second_socket = FakeWebSocket()
    first_id = uuid4()
    second_id = uuid4()
    _add_connection(manager, "room", first_socket, first_id)
    _add_connection(manager, "room", second_socket, second_id)

    message = UserConnectedMessage.create(id=first_id, name="first")

    asyncio.run(manager.send_broadcast(message, "room", exclude={first_id}))

    assert first_socket.sent == []
    assert second_socket.sent == [message.to_json()]


def test_connect_new_connection_accepts_subprotocol() -> None:
    manager = WebSocketManager()
    socket = FakeWebSocket()
    user_id = uuid4()

    status = asyncio.run(
        manager.connect(
            cast("WebSocket", socket),
            "room",
            user_id,
            subprotocol="room-token",
        )
    )

    assert status is ConnectStatus.NEW
    assert socket.accepted is True
    assert socket.subprotocol == "room-token"
    assert user_id in manager.active_connections["room"]


def test_connect_replaces_connection_and_closes_old_with_4001() -> None:
    manager = WebSocketManager()
    user_id = uuid4()
    old_socket = FakeWebSocket()
    new_socket = FakeWebSocket()

    asyncio.run(manager.connect(cast("WebSocket", old_socket), "room", user_id))
    status = asyncio.run(
        manager.connect(cast("WebSocket", new_socket), "room", user_id)
    )

    assert status is ConnectStatus.REPLACED
    assert old_socket.closed is True
    assert old_socket.code == 4001
    assert manager.active_connections["room"][user_id].websocket is new_socket


def test_connect_after_disconnect_returns_reconnected() -> None:
    manager = WebSocketManager()
    user_id = uuid4()
    old_socket = FakeWebSocket()
    new_socket = FakeWebSocket()

    asyncio.run(manager.connect(cast("WebSocket", old_socket), "room", user_id))
    asyncio.run(
        manager.handle_disconnect(
            "room", user_id, cast("WebSocket", old_socket)
        )
    )
    status = asyncio.run(
        manager.connect(cast("WebSocket", new_socket), "room", user_id)
    )

    assert status is ConnectStatus.RECONNECTED


def test_handle_disconnect_ignores_stale_websocket() -> None:
    manager = WebSocketManager()
    user_id = uuid4()
    old_socket = FakeWebSocket()
    new_socket = FakeWebSocket()

    asyncio.run(manager.connect(cast("WebSocket", old_socket), "room", user_id))
    asyncio.run(manager.connect(cast("WebSocket", new_socket), "room", user_id))

    result = asyncio.run(
        manager.handle_disconnect(
            "room", user_id, cast("WebSocket", old_socket)
        )
    )

    assert result is None
    connection = asyncio.run(manager.get_room_connection("room", user_id))
    assert connection is not None
    assert connection.is_disconnected is False


def test_handle_disconnect_marks_current_websocket() -> None:
    manager = WebSocketManager()
    user_id = uuid4()
    socket = FakeWebSocket()

    asyncio.run(manager.connect(cast("WebSocket", socket), "room", user_id))
    result = asyncio.run(
        manager.handle_disconnect("room", user_id, cast("WebSocket", socket))
    )

    assert result is not None
    assert result.is_disconnected is True
