import asyncio

from redis.asyncio import Redis
from redis.asyncio.client import PubSub

from domain.ports import EventBus
from domain.events import LobbyDeletedEvent
from infrastructure.logger import get_logger


logger = get_logger(f"{__name__}.LobbyExpiryListener")

LOBBY_KEY_PREFIX = "lobby:"


class LobbyExpiryListener:
    """Публикует ``LobbyDeletedEvent`` при истечении TTL лобби в Redis.

    Redis удаляет ключи с истёкшим TTL самостоятельно, поэтому приложение
    не может узнать об этом через обычные операции. Слушатель подписывается
    на keyspace-уведомления об истечении ключей и превращает событие
    ``lobby:{id}`` в доменное событие удаления лобби.
    """

    def __init__(self, redis: Redis, event_bus: EventBus) -> None:
        self._redis = redis
        self._event_bus = event_bus
        self._task: asyncio.Task[None] | None = None
        self._pubsub: PubSub | None = None

    async def start(self) -> None:
        """Включает уведомления Redis и запускает прослушивание."""
        if self._task is not None:
            return

        await self._enable_expiry_notifications()

        pubsub = self._redis.pubsub()
        try:
            await pubsub.psubscribe(self._expired_channel())
        except Exception:
            await pubsub.aclose()
            raise

        self._pubsub = pubsub
        self._task = asyncio.create_task(self._listen())
        logger.info("Слушатель истечения лобби запущен")

    async def stop(self) -> None:
        """Останавливает прослушивание и освобождает соединение."""
        task = self._task
        self._task = None

        if task is not None:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
            except Exception as e:
                logger.error(f"Слушатель истечения лобби завершился: {e}")

        pubsub = self._pubsub
        self._pubsub = None
        if pubsub is not None:
            await pubsub.aclose()

        logger.info("Слушатель истечения лобби остановлен")

    async def _enable_expiry_notifications(self) -> None:
        """Best-effort включает ``notify-keyspace-events`` в Redis."""
        try:
            config = await self._redis.config_get("notify-keyspace-events")
            current = config.get("notify-keyspace-events") or ""
            missing = "".join(
                flag for flag in ("E", "x") if flag not in current
            )
            if missing:
                await self._redis.config_set(
                    "notify-keyspace-events", current + missing
                )
        except Exception as e:
            logger.warning(
                "Не удалось включить notify-keyspace-events в Redis: "
                f"{e}. Уведомления LobbyDeleted по TTL могут не работать."
            )

    def _expired_channel(self) -> str:
        db = self._redis.connection_pool.connection_kwargs.get("db", 0)
        return f"__keyevent@{db}__:expired"

    async def _listen(self) -> None:
        assert self._pubsub is not None
        async for message in self._pubsub.listen():
            if not isinstance(message, dict):
                continue
            if message.get("type") != "pmessage":
                continue

            key = message.get("data")
            if not isinstance(key, str):
                continue

            lobby_id = self._lobby_id_from_key(key)
            if lobby_id is None:
                continue

            try:
                lobby_deleted = LobbyDeletedEvent(lobby_id=lobby_id)
                await self._event_bus.publish(lobby_deleted)
            except Exception as e:
                logger.error(
                    f"Не удалось обработать истечение лобби {lobby_id}: {e}"
                )

    @staticmethod
    def _lobby_id_from_key(key: str) -> str | None:
        if not key.startswith(LOBBY_KEY_PREFIX):
            return None
        lobby_id = key.removeprefix(LOBBY_KEY_PREFIX)
        return lobby_id or None
