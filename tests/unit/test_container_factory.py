import asyncio
from typing import Any
from unittest.mock import AsyncMock
from collections.abc import Mapping, Callable

from dishka import AsyncContainer

from domain.ports import EventBus, LobbyRepository, AvatarRepository
from application.use_cases import JoinLobbyUseCase, GetUserAvatarUseCase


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
