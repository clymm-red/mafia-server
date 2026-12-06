import asyncio
from uuid import uuid4
from types import SimpleNamespace
from unittest.mock import AsyncMock

from domain.ports import EventBus, BotRepository, LobbyRepository
from domain.errors import LobbyFullError, NotLobbyAdminError
from domain.events import UserJoinedEvent
from application.dto import LobbyDTO
from application.use_cases.lobby import AddBotsToLobbyUseCase


def _user(name: str, is_bot: bool = False) -> SimpleNamespace:
    return SimpleNamespace(
        id=uuid4(),
        username=name,
        email=f"{name}@example.com",
        is_bot=is_bot,
    )


def test_add_bots_creates_and_saves_bots() -> None:
    async def scenario() -> None:
        admin = _user("Admin")
        initial_lobby = SimpleNamespace(
            id="lobby-1",
            admin=admin,
            max_players=5,
            participants=[admin],
        )
        updated_lobby = SimpleNamespace(
            id="lobby-1",
            admin=admin,
            max_players=5,
            participants=[
                admin,
                _user("Бот-1", is_bot=True),
                _user("Бот-2", is_bot=True),
            ],
        )

        lobby_repository = AsyncMock(spec=LobbyRepository)
        lobby_repository.get_lobby_by_id.side_effect = [
            initial_lobby,
            updated_lobby,
        ]
        bot_repository = AsyncMock(spec=BotRepository)
        event_bus = AsyncMock(spec=EventBus)

        use_case = AddBotsToLobbyUseCase(
            lobby_repository, bot_repository, event_bus
        )

        result = await use_case.execute("lobby-1", admin.id, 2)

        assert isinstance(result, LobbyDTO)
        assert len(bot_repository.save_bot.await_args_list) == 2
        assert lobby_repository.add_participant.await_count == 2
        assert event_bus.publish.await_count == 2
        assert all(
            isinstance(call.args[0], UserJoinedEvent)
            for call in event_bus.publish.await_args_list
        )
        saved_bots = [
            call.args[0] for call in bot_repository.save_bot.await_args_list
        ]
        assert all(bot.is_bot for bot in saved_bots)
        assert [str(bot.username) for bot in saved_bots] == ["Бот-1", "Бот-2"]

    asyncio.run(scenario())


def test_add_bots_rejects_non_admin() -> None:
    async def scenario() -> None:
        admin = _user("Admin")
        lobby = SimpleNamespace(
            id="lobby-1",
            admin=admin,
            max_players=5,
            participants=[admin],
        )
        lobby_repository = AsyncMock(spec=LobbyRepository)
        lobby_repository.get_lobby_by_id.return_value = lobby
        bot_repository = AsyncMock(spec=BotRepository)
        event_bus = AsyncMock(spec=EventBus)

        use_case = AddBotsToLobbyUseCase(
            lobby_repository, bot_repository, event_bus
        )

        try:
            await use_case.execute("lobby-1", uuid4(), 1)
        except NotLobbyAdminError:
            pass
        else:
            raise AssertionError("NotLobbyAdminError was not raised")

        bot_repository.save_bot.assert_not_awaited()

    asyncio.run(scenario())


def test_add_bots_rejects_lobby_without_free_seats() -> None:
    async def scenario() -> None:
        admin = _user("Admin")
        lobby = SimpleNamespace(
            id="lobby-1",
            admin=admin,
            max_players=1,
            participants=[admin],
        )
        lobby_repository = AsyncMock(spec=LobbyRepository)
        lobby_repository.get_lobby_by_id.return_value = lobby
        bot_repository = AsyncMock(spec=BotRepository)
        event_bus = AsyncMock(spec=EventBus)

        use_case = AddBotsToLobbyUseCase(
            lobby_repository, bot_repository, event_bus
        )

        try:
            await use_case.execute("lobby-1", admin.id, 1)
        except LobbyFullError:
            pass
        else:
            raise AssertionError("LobbyFullError was not raised")

        bot_repository.save_bot.assert_not_awaited()

    asyncio.run(scenario())
