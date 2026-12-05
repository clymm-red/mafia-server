import asyncio
from uuid import uuid4
from types import SimpleNamespace
from unittest.mock import AsyncMock

from domain.enums import Role
from domain.value_objects import RoleSet
from application.use_cases.lobby import StartLobbyGameUseCase


def test_start_game_creates_and_starts_game():
    async def scenario() -> None:
        admin_id, second_id = uuid4(), uuid4()
        lobby = SimpleNamespace(
            id="lobby-1",
            admin=SimpleNamespace(id=admin_id),
            participants=[
                SimpleNamespace(id=admin_id),
                SimpleNamespace(id=second_id),
            ],
        )
        lobby_repository = AsyncMock()
        lobby_repository.get_lobby_by_id.return_value = lobby

        game = SimpleNamespace(id="lobby-1")
        game_service = AsyncMock()
        game_service.create_game_from_lobby.return_value = game

        game_manager = AsyncMock()
        websocket_manager = AsyncMock()
        websocket_manager.get_room_connection.return_value = SimpleNamespace(
            is_disconnected=False
        )

        use_case = StartLobbyGameUseCase(
            lobby_repository,
            game_service,
            game_manager,
            websocket_manager,
        )
        role_set = RoleSet([Role.CITIZEN, Role.MAFIA_MEMBER])

        result = await use_case.execute("lobby-1", admin_id, role_set)

        assert result.game_id == "lobby-1"
        game_service.create_game_from_lobby.assert_awaited_once_with(
            lobby, role_set
        )
        game_manager.start_game.assert_awaited_once_with(game)
        assert websocket_manager.get_room_connection.await_count == 2

    asyncio.run(scenario())
