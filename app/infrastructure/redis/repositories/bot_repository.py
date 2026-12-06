from uuid import UUID
from typing import Any, cast

import redis.asyncio as redis

from domain.ports import BotRepository
from domain.entities import User
from domain.value_objects import Email, Username
from infrastructure.logger import get_logger
from infrastructure.error_handling import handle_redis_errors


logger = get_logger(f"{__name__}.RedisBotRepository")


class RedisBotRepository(BotRepository):
    """Хранит виртуальных игроков-ботов в Redis."""

    def __init__(self, redis_client: redis.Redis) -> None:
        self._redis = redis_client
        self._BOT_KEY = "bot:{bot_id}"
        self._BOT_TTL = 60 * 60 * 24

    @handle_redis_errors
    async def save_bot(self, user: User) -> None:
        logger.debug(f"save_bot {user.id}")
        key = self._BOT_KEY.format(bot_id=user.id)
        async with self._redis.pipeline(transaction=True) as pipe:
            await pipe.hset(
                key,
                mapping={
                    "id": str(user.id),
                    "username": str(user.username),
                    "email": str(user.email),
                    "hashed_password": user.hashed_password,
                },
            )
            await pipe.expire(key, self._BOT_TTL)
            await pipe.execute()

    @handle_redis_errors
    async def get_bot_by_id(self, bot_id: UUID) -> User | None:
        logger.debug(f"get_bot_by_id {bot_id}")
        data = cast(
            dict[str, Any],
            await self._redis.hgetall(self._BOT_KEY.format(bot_id=bot_id)),
        )
        if not data:
            return None

        return User(
            id=UUID(data["id"]),
            username=Username(data["username"]),
            email=Email(data["email"]),
            hashed_password=data.get("hashed_password", ""),
            is_bot=True,
        )
