import asyncio

from application.services import GameLockService


def test_lock_serializes_operations_for_same_game() -> None:
    async def scenario() -> None:
        locks = GameLockService()
        order: list[str] = []

        async def worker(name: str) -> None:
            async with locks.acquire("game-1"):
                order.append(f"{name}:start")
                await asyncio.sleep(0)
                order.append(f"{name}:end")

        await asyncio.gather(worker("a"), worker("b"))

        assert order == ["a:start", "a:end", "b:start", "b:end"]

    asyncio.run(scenario())


def test_locks_for_different_games_do_not_block_each_other() -> None:
    async def scenario() -> None:
        locks = GameLockService()
        first_acquired = asyncio.Event()
        release_first = asyncio.Event()

        async def first() -> None:
            async with locks.acquire("game-1"):
                first_acquired.set()
                await release_first.wait()

        async def second() -> None:
            await first_acquired.wait()
            async with locks.acquire("game-2"):
                release_first.set()

        await asyncio.wait_for(asyncio.gather(first(), second()), timeout=1)

    asyncio.run(scenario())
