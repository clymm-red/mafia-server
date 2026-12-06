import asyncio
from typing import Any
from unittest.mock import AsyncMock
from collections.abc import Mapping, Callable

from dishka import AsyncContainer

from domain.ports import (
    EventBus,
    LLMClient,
    BotLLMClient,
    BotRepository,
    GameRepository,
    LobbyRepository,
    AvatarRepository,
    WebSocketNotifier,
    RoomTokenRepository,
)
from application.services import BotService, GameManagerService
from application.use_cases import (
    JoinLobbyUseCase,
    GetUserAvatarUseCase,
    AddBotsToLobbyUseCase,
)


def test_container_factory_overrides_dependencies(
    container_factory: Callable[[Mapping[Any, Any] | None], AsyncContainer],
) -> None:
    async def scenario() -> None:
        lobby_repository = AsyncMock(spec=LobbyRepository)
        avatar_repository = AsyncMock(spec=AvatarRepository)
        event_bus = AsyncMock(spec=EventBus)

        async with container_factory(
            {
                LobbyRepository: lobby_repository,
                AvatarRepository: avatar_repository,
                EventBus: event_bus,
            }
        ) as container:
            async with container() as request_container:
                lobby_use_case = await request_container.get(JoinLobbyUseCase)
                avatar_use_case = await request_container.get(
                    GetUserAvatarUseCase
                )

        assert lobby_use_case._lobby_repository is lobby_repository
        assert lobby_use_case._event_bus is event_bus
        assert avatar_use_case._avatar_repository is avatar_repository

    asyncio.run(scenario())


def test_container_resolves_bot_dependencies(
    container_factory: Callable[[Mapping[Any, Any] | None], AsyncContainer],
) -> None:
    async def scenario() -> None:
        lobby_repository = AsyncMock(spec=LobbyRepository)
        game_repository = AsyncMock(spec=GameRepository)
        bot_repository = AsyncMock(spec=BotRepository)
        room_token_repository = AsyncMock(spec=RoomTokenRepository)
        event_bus = AsyncMock(spec=EventBus)
        websocket_notifier = AsyncMock(spec=WebSocketNotifier)
        llm_client = AsyncMock(spec=LLMClient)
        bot_llm_client = AsyncMock(spec=BotLLMClient)

        async with container_factory(
            {
                LobbyRepository: lobby_repository,
                GameRepository: game_repository,
                BotRepository: bot_repository,
                RoomTokenRepository: room_token_repository,
                EventBus: event_bus,
                WebSocketNotifier: websocket_notifier,
                LLMClient: llm_client,
                BotLLMClient: bot_llm_client,
            }
        ) as container:
            async with container() as request_container:
                add_bots_use_case = await request_container.get(
                    AddBotsToLobbyUseCase
                )
            game_manager = await container.get(GameManagerService)

        assert add_bots_use_case._lobby_repository is lobby_repository
        assert add_bots_use_case._bot_repository is bot_repository
        assert add_bots_use_case._event_bus is event_bus
        assert isinstance(game_manager._bot_service, BotService)
        assert game_manager._bot_service._llm_client is bot_llm_client

    asyncio.run(scenario())
