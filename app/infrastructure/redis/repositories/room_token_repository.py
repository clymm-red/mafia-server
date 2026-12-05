from uuid import UUID

import redis.asyncio as redis

from domain.ports import RoomTokenState, RoomTokenRepository
from infrastructure.logger import get_logger
from infrastructure.error_handling import handle_redis_errors


logger = get_logger(f"{__name__}.RedisRoomTokenRepository")


def _as_str(value: str | bytes) -> str:
    if isinstance(value, bytes):
        return value.decode()
    return value


class RedisRoomTokenRepository(RoomTokenRepository):
    """Redis-реализация хранилища актуальных room-токенов.

    Ключи:
    - ``room_token:{user_id}`` — хэш ``{jti, room_id}``, TTL как у токена;
    - ``room_token_users:{room_id}`` — множество пользователей, чтобы можно
      было отозвать все токены комнаты при её удалении или завершении игры.
    """

    def __init__(self, redis_client: redis.Redis) -> None:
        self._redis = redis_client
        self._TOKEN_KEY = "room_token:{user_id}"
        self._ROOM_USERS_KEY = "room_token_users:{room_id}"

    @handle_redis_errors
    async def save(
        self,
        user_id: UUID,
        room_id: str,
        jti: str,
        ttl_seconds: int,
    ) -> None:
        logger.debug("save")
        token_key = self._TOKEN_KEY.format(user_id=user_id)
        old_room_id = await self._redis.hget(token_key, "room_id")

        async with self._redis.pipeline(transaction=True) as pipe:
            if old_room_id:
                old_room_id = _as_str(old_room_id)
            if old_room_id and old_room_id != room_id:
                await pipe.srem(
                    self._ROOM_USERS_KEY.format(room_id=old_room_id),
                    str(user_id),
                )

            await pipe.hset(
                token_key,
                mapping={"jti": jti, "room_id": room_id},
            )
            await pipe.expire(token_key, ttl_seconds)

            room_users_key = self._ROOM_USERS_KEY.format(room_id=room_id)
            await pipe.sadd(room_users_key, str(user_id))
            await pipe.expire(room_users_key, ttl_seconds)
            await pipe.execute()

    @handle_redis_errors
    async def get(self, user_id: UUID) -> RoomTokenState | None:
        logger.debug("get")
        data = await self._redis.hgetall(
            self._TOKEN_KEY.format(user_id=user_id)
        )
        if not data:
            return None

        jti = data.get("jti")
        room_id = data.get("room_id")
        if not jti or not room_id:
            return None

        return RoomTokenState(
            room_id=_as_str(room_id),
            jti=_as_str(jti),
        )

    @handle_redis_errors
    async def delete(self, user_id: UUID) -> None:
        logger.debug("delete")
        token_key = self._TOKEN_KEY.format(user_id=user_id)
        old_room_id = await self._redis.hget(token_key, "room_id")

        async with self._redis.pipeline(transaction=True) as pipe:
            await pipe.delete(token_key)
            if old_room_id:
                await pipe.srem(
                    self._ROOM_USERS_KEY.format(room_id=_as_str(old_room_id)),
                    str(user_id),
                )
            await pipe.execute()

    @handle_redis_errors
    async def delete_for_room(self, room_id: str) -> None:
        logger.debug("delete_for_room")
        room_users_key = self._ROOM_USERS_KEY.format(room_id=room_id)
        user_ids = await self._redis.smembers(room_users_key)

        async with self._redis.pipeline(transaction=True) as pipe:
            for user_id in user_ids:
                await pipe.delete(self._TOKEN_KEY.format(user_id=user_id))
            await pipe.delete(room_users_key)
            await pipe.execute()
