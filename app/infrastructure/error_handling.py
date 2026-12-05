from functools import wraps
from collections.abc import Callable, Awaitable

import redis.asyncio as redis
from sqlalchemy.exc import SQLAlchemyError
from botocore.exceptions import ClientError, BotoCoreError

from domain.errors import ActionAlreadyPerformedError
from infrastructure.exceptions import (
    CacheException,
    StorageException,
    DatabaseException,
)


def handle_database_errors[**P, R](
    func: Callable[P, Awaitable[R]],
) -> Callable[P, Awaitable[R]]:
    """Превращает ошибки SQLAlchemy в DatabaseException."""

    @wraps(func)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return await func(*args, **kwargs)
        except SQLAlchemyError as exc:
            raise DatabaseException() from exc

    return wrapper


def handle_storage_errors[**P, R](
    func: Callable[P, Awaitable[R]],
) -> Callable[P, Awaitable[R]]:
    """Превращает ошибки S3/RustFS в StorageException."""

    @wraps(func)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return await func(*args, **kwargs)
        except (ClientError, BotoCoreError) as exc:
            raise StorageException() from exc

    return wrapper


def handle_redis_errors[**P, R](
    func: Callable[P, Awaitable[R]],
) -> Callable[P, Awaitable[R]]:
    """Превращает ошибки Redis в CacheException."""

    @wraps(func)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return await func(*args, **kwargs)
        except redis.WatchError as exc:
            raise ActionAlreadyPerformedError() from exc
        except redis.RedisError as exc:
            raise CacheException() from exc

    return wrapper
