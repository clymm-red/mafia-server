import os
import asyncio
from types import SimpleNamespace
from typing import Any, cast
from collections.abc import AsyncIterator

from redis.asyncio import Redis, from_url

from domain.ports import EventBus
from domain.events import DomainEvent, LobbyDeletedEvent
from infrastructure.websocket.lobby_expiry_listener import LobbyExpiryListener


class FakePubSub:
    def __init__(self, messages: list[dict[str, Any]] | None = None) -> None:
        self._messages = messages or []
        self.patterns: list[str] = []
        self.closed = False

    async def psubscribe(self, pattern: str) -> None:
        self.patterns.append(pattern)

    async def listen(self) -> AsyncIterator[dict[str, Any]]:
        for message in self._messages:
            yield message
        # Держим цикл запущенным, как настоящий pubsub до отмены задачи.
        await asyncio.Event().wait()

    async def aclose(self) -> None:
        self.closed = True


class FakeRedis:
    def __init__(
        self,
        pubsub: FakePubSub,
        config: str = "",
        db: int = 0,
    ) -> None:
        self._pubsub = pubsub
        self._config = config
        self.config_set_calls: list[tuple[str, str]] = []
        self.connection_pool = SimpleNamespace(connection_kwargs={"db": db})

    def pubsub(self) -> FakePubSub:
        return self._pubsub

    async def config_get(self, name: str) -> dict[str, str]:
        return {name: self._config}

    async def config_set(self, name: str, value: str) -> None:
        self.config_set_calls.append((name, value))
        self._config = value


class RecordingEventBus(EventBus):
    def __init__(self, fail_first: bool = False) -> None:
        self.events: list[LobbyDeletedEvent] = []
        self.published = asyncio.Event()
        self._fail_first = fail_first

    async def publish(self, event: DomainEvent) -> None:
        if self._fail_first:
            self._fail_first = False
            raise RuntimeError("publish failed")
        assert isinstance(event, LobbyDeletedEvent)
        self.events.append(event)
        self.published.set()


def _make_listener(
    messages: list[dict[str, Any]] | None = None,
    config: str = "",
    db: int = 0,
    fail_first: bool = False,
) -> tuple[LobbyExpiryListener, FakeRedis, FakePubSub, RecordingEventBus]:
    pubsub = FakePubSub(messages)
    redis = FakeRedis(pubsub, config=config, db=db)
    event_bus = RecordingEventBus(fail_first=fail_first)
    listener = LobbyExpiryListener(
        cast(Redis, redis),
        event_bus,
    )
    return listener, redis, pubsub, event_bus


def test_expired_lobby_key_publishes_lobby_deleted() -> None:
    async def scenario() -> None:
        messages = [
            {"type": "psubscribe", "data": "__keyevent@0__:expired"},
            {"type": "pmessage", "data": "lobby:abc123"},
            {"type": "pmessage", "data": "lobby_participants:abc123"},
            {"type": "pmessage", "data": "game:abc123"},
            {"type": "pmessage", "data": "lobby:"},
        ]
        listener, redis, pubsub, event_bus = _make_listener(messages, db=2)

        await listener.start()
        try:
            await asyncio.wait_for(event_bus.published.wait(), timeout=1)
            # Даём циклу дочитать остальные сообщения.
            await asyncio.sleep(0.05)
        finally:
            await listener.stop()

        assert pubsub.patterns == ["__keyevent@2__:expired"]
        assert redis.config_set_calls == [("notify-keyspace-events", "Ex")]
        assert event_bus.events == [LobbyDeletedEvent(lobby_id="abc123")]

    asyncio.run(scenario())


def test_non_lobby_keys_are_ignored() -> None:
    async def scenario() -> None:
        messages = [
            {"type": "pmessage", "data": "lobby_participants:abc123"},
            {"type": "pmessage", "data": "game:abc123"},
            {"type": "pmessage", "data": "active_users"},
        ]
        listener, _, _, event_bus = _make_listener(messages)

        await listener.start()
        try:
            await asyncio.sleep(0.05)
        finally:
            await listener.stop()

        assert event_bus.events == []

    asyncio.run(scenario())


def test_stop_cancels_listener_and_closes_pubsub() -> None:
    async def scenario() -> None:
        listener, _, pubsub, _ = _make_listener()

        await listener.start()
        await listener.stop()

        assert pubsub.closed is True

    asyncio.run(scenario())


def test_start_does_not_override_existing_notification_flags() -> None:
    async def scenario() -> None:
        listener, redis, _, _ = _make_listener(config="KxE")

        await listener.start()
        try:
            assert redis.config_set_calls == []
        finally:
            await listener.stop()

    asyncio.run(scenario())


def test_publish_error_does_not_stop_listener() -> None:
    async def scenario() -> None:
        messages = [
            {"type": "pmessage", "data": "lobby:first"},
            {"type": "pmessage", "data": "lobby:second"},
        ]
        listener, _, _, event_bus = _make_listener(messages, fail_first=True)

        await listener.start()
        try:
            await asyncio.wait_for(event_bus.published.wait(), timeout=1)
        finally:
            await listener.stop()

        assert event_bus.events == [LobbyDeletedEvent(lobby_id="second")]

    asyncio.run(scenario())


def test_real_redis_expiry_publishes_lobby_deleted() -> None:
    async def scenario() -> None:
        url = os.getenv("REDIS_URL", "redis://localhost:6379")
        redis = from_url(url, decode_responses=True)
        event_bus = RecordingEventBus()
        listener = LobbyExpiryListener(redis, event_bus)

        await listener.start()
        try:
            await redis.set("lobby:ttl-test", "1", ex=1)
            await asyncio.wait_for(event_bus.published.wait(), timeout=5)
        finally:
            await listener.stop()
            await redis.delete("lobby:ttl-test")
            await redis.aclose()

        assert LobbyDeletedEvent(lobby_id="ttl-test") in event_bus.events

    asyncio.run(scenario())
