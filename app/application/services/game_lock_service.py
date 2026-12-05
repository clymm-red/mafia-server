import asyncio
from contextlib import asynccontextmanager
from collections import defaultdict
from collections.abc import AsyncGenerator


class GameLockService:
    """Сериализует операции над одной игрой в пределах процесса.

    Репозиторий хранит игру целиком, поэтому параллельные сценарии
    «прочитать — изменить — сохранить» могут затереть изменения друг друга.
    Лок по ``game_id`` закрывает эту гонку для HTTP-запросов и игрового цикла,
    которые выполняются в одном event loop.
    """

    def __init__(self) -> None:
        self._locks: dict[str, asyncio.Lock] = {}
        self._users: dict[str, int] = defaultdict(int)
        self._guard = asyncio.Lock()

    @asynccontextmanager
    async def acquire(self, game_id: str) -> AsyncGenerator[None]:
        async with self._guard:
            lock = self._locks.get(game_id)
            if lock is None:
                lock = asyncio.Lock()
                self._locks[game_id] = lock
            self._users[game_id] += 1

        try:
            async with lock:
                yield
        finally:
            async with self._guard:
                self._users[game_id] -= 1
                if self._users[game_id] == 0:
                    del self._users[game_id]
                    del self._locks[game_id]
