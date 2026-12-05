import json
import asyncio
from uuid import uuid4
from typing import cast
from unittest.mock import AsyncMock

from domain.ports import RoomTokenRepository
from domain.events import (
    UserLeftEvent,
    UserJoinedEvent,
    UserKickedEvent,
    GameStartedEvent,
    LobbyDeletedEvent,
    UserConnectedEvent,
    UserDisconnectedEvent,
)
from domain.value_objects import UserRef, Username
from infrastructure.websocket.messages import (
    UserLeftMessage,
    UserJoinedMessage,
    UserKickedMessage,
    GameStartedMessage,
    LobbyDeletedMessage,
    UserConnectedMessage,
    UserDisconnectedMessage,
)
from infrastructure.websocket.event_bus import WebSocketEventBus
from infrastructure.websocket.websocket_manager import WebSocketManager
from infrastructure.websocket.game_event_handler import (
    GameWebSocketEventHandler,
)
from infrastructure.websocket.lobby_event_handler import (
    LobbyWebSocketEventHandler,
)


def _make_event_bus() -> tuple[WebSocketEventBus, AsyncMock]:
    manager = AsyncMock(spec=WebSocketManager)
    room_tokens = AsyncMock(spec=RoomTokenRepository)
    lobby_handler = LobbyWebSocketEventHandler(
        cast(WebSocketManager, manager), room_tokens
    )
    game_handler = GameWebSocketEventHandler(cast(WebSocketManager, manager))
    return WebSocketEventBus(lobby_handler, game_handler), manager


def _user_ref(name: str = "Alice") -> UserRef:
    return UserRef(id=uuid4(), username=Username(name))


def test_user_joined_maps_to_lobby_message() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        user = _user_ref()

        await event_bus.publish(UserJoinedEvent(lobby_id="lobby-1", user=user))

        manager.send_broadcast.assert_awaited_once()
        message = manager.send_broadcast.await_args.args[0]
        assert isinstance(message, UserJoinedMessage)
        assert message.payload.id == user.id
        assert message.payload.name == "Alice"

    asyncio.run(scenario())


def test_user_disconnected_excludes_user_from_broadcast() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        user = _user_ref()

        await event_bus.publish(
            UserDisconnectedEvent(lobby_id="lobby-1", user=user)
        )

        manager.send_broadcast.assert_awaited_once()
        message, room_id = manager.send_broadcast.await_args.args
        assert isinstance(message, UserDisconnectedMessage)
        assert room_id == "lobby-1"
        assert manager.send_broadcast.await_args.kwargs["exclude"] == {user.id}

    asyncio.run(scenario())


def test_user_left_removes_connection_before_broadcast() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        user = _user_ref()

        await event_bus.publish(UserLeftEvent(lobby_id="lobby-1", user=user))

        assert [call[0] for call in manager.mock_calls] == [
            "remove_connection",
            "send_broadcast",
        ]
        message = manager.send_broadcast.await_args.args[0]
        assert isinstance(message, UserLeftMessage)

    asyncio.run(scenario())


def test_user_kicked_broadcasts_before_removing_connection() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        user = _user_ref()

        await event_bus.publish(UserKickedEvent(lobby_id="lobby-1", user=user))

        assert [call[0] for call in manager.mock_calls] == [
            "send_broadcast",
            "remove_connection",
        ]
        message = manager.send_broadcast.await_args.args[0]
        assert isinstance(message, UserKickedMessage)
        assert message.payload.user_id == user.id

    asyncio.run(scenario())


def test_lobby_deleted_broadcasts_before_closing_connections() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()

        await event_bus.publish(LobbyDeletedEvent(lobby_id="lobby-1"))

        assert [call[0] for call in manager.mock_calls] == [
            "send_broadcast",
            "delete_all_connections",
        ]
        message = manager.send_broadcast.await_args.args[0]
        assert isinstance(message, LobbyDeletedMessage)
        assert message.payload.id == "lobby-1"

    asyncio.run(scenario())


def test_game_started_maps_text() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()

        await event_bus.publish(
            GameStartedEvent(lobby_id="lobby-1", text="Игра началась")
        )

        manager.send_broadcast.assert_awaited_once()
        message = manager.send_broadcast.await_args.args[0]
        assert isinstance(message, GameStartedMessage)
        assert message.payload.text == "Игра началась"

    asyncio.run(scenario())


def test_user_connected_maps_to_lobby_message() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        user = _user_ref()

        await event_bus.publish(
            UserConnectedEvent(lobby_id="lobby-1", user=user)
        )

        manager.send_broadcast.assert_awaited_once()
        message = manager.send_broadcast.await_args.args[0]
        assert isinstance(message, UserConnectedMessage)
        assert message.payload.id == user.id

    asyncio.run(scenario())


def test_lobby_event_envelope_uses_class_name_and_topic() -> None:
    event = UserConnectedMessage.create(id=uuid4(), name="Alice")

    dumped = json.loads(event.to_json())

    assert set(dumped) == {"topic", "event", "timestamp", "payload"}
    assert dumped["topic"] == "Lobby"
    assert dumped["event"] == "UserConnected"
