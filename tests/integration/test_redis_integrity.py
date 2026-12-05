import os
import asyncio
from uuid import UUID, uuid4
from typing import Any
from datetime import datetime
from unittest.mock import AsyncMock

import pytest
import redis.asyncio as aioredis

from domain.ports import UserRepository
from domain.errors import UserNotInLobbyError
from infrastructure.redis.repositories import (
    RedisGameRepository,
    RedisLobbyRepository,
)


REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")


async def _hset(
    client: aioredis.Redis,
    key: str,
    mapping: dict[str, Any],
) -> None:
    command: list[Any] = ["HSET", key]
    for field, value in mapping.items():
        command.extend([field, value])
    await client.execute_command(*command)


def _lobby_mapping(lobby_id: str, admin_id: UUID) -> dict[str, str]:
    return {
        "id": lobby_id,
        "admin_id": str(admin_id),
        "max_players": "5",
        "created_at": datetime.now().isoformat(),
    }


def _game_mapping(game_id: str, admin_id: UUID) -> dict[str, str]:
    return {
        "id": game_id,
        "admin_id": str(admin_id),
        "round_count": "0",
        "start_date": datetime.now().isoformat(),
        "game_status": "In progress",
        "game_stage": "DayIntro",
        "winner_team": "None",
        "finish_date": "",
    }


def _player_mapping(user_id: UUID) -> dict[str, str]:
    return {
        "user_id": str(user_id),
        "is_alive": "1",
        "votes_count": "0",
        "role_name": "Citizen",
        "status_list": "",
    }


async def _new_client() -> aioredis.Redis:
    return aioredis.from_url(REDIS_URL, decode_responses=True)


def _game_repository(client: aioredis.Redis) -> RedisGameRepository:
    return RedisGameRepository(client, AsyncMock(spec=UserRepository))


def _lobby_repository(client: aioredis.Redis) -> RedisLobbyRepository:
    return RedisLobbyRepository(client, AsyncMock(spec=UserRepository))


def test_remove_participant_does_not_touch_other_lobby() -> None:
    async def scenario() -> None:
        client = await _new_client()
        try:
            repo = _lobby_repository(client)
            lobby_a, lobby_b = "lobbyaaa", "lobbybbb"
            admin, user = uuid4(), uuid4()

            await _hset(
                client,
                f"lobby:{lobby_a}",
                _lobby_mapping(lobby_a, admin),
            )
            await client.sadd(f"lobby_participants:{lobby_a}", str(user))
            await _hset(client, "active_users", {str(user): lobby_b})

            with pytest.raises(UserNotInLobbyError):
                await repo.remove_participant(lobby_a, user)

            assert await client.hget("active_users", str(user)) == lobby_b
            assert await client.sismember(
                f"lobby_participants:{lobby_a}", str(user)
            )
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_admin_leave_does_not_delete_lobby_active_elsewhere() -> None:
    async def scenario() -> None:
        client = await _new_client()
        try:
            repo = _lobby_repository(client)
            lobby_a, lobby_b = "lobbyaaa", "lobbybbb"
            admin = uuid4()

            await _hset(
                client,
                f"lobby:{lobby_a}",
                _lobby_mapping(lobby_a, admin),
            )
            await client.sadd(f"lobby_participants:{lobby_a}", str(admin))
            await _hset(client, "active_users", {str(admin): lobby_b})

            with pytest.raises(UserNotInLobbyError):
                await repo.remove_participant(lobby_a, admin)

            assert await client.exists(f"lobby:{lobby_a}")
            assert await client.hget("active_users", str(admin)) == lobby_b
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_delete_lobby_keeps_active_users_of_other_rooms() -> None:
    async def scenario() -> None:
        client = await _new_client()
        try:
            repo = _lobby_repository(client)
            lobby_id = "lobbyaaa"
            admin, participant = uuid4(), uuid4()

            await _hset(
                client,
                f"lobby:{lobby_id}",
                _lobby_mapping(lobby_id, admin),
            )
            await client.sadd(
                f"lobby_participants:{lobby_id}",
                str(admin),
                str(participant),
            )
            await _hset(
                client,
                "active_users",
                {
                    str(admin): lobby_id,
                    str(participant): "other-room",
                },
            )

            await repo.delete_lobby(lobby_id)

            assert not await client.exists(f"lobby:{lobby_id}")
            assert not await client.exists(f"lobby_participants:{lobby_id}")
            assert await client.hget("active_users", str(admin)) is None
            assert (
                await client.hget("active_users", str(participant))
                == "other-room"
            )
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_delete_game_removes_state_without_wrongtype_error() -> None:
    async def scenario() -> None:
        client = await _new_client()
        try:
            repo = _game_repository(client)
            game_id = "gameaaaa"
            admin, player = uuid4(), uuid4()

            await _hset(
                client,
                f"game:{game_id}",
                _game_mapping(game_id, admin),
            )
            await client.sadd(
                f"game_participants:{game_id}",
                str(admin),
                str(player),
            )
            await _hset(client, f"player:{admin}", _player_mapping(admin))
            await _hset(client, f"player:{player}", _player_mapping(player))
            await _hset(
                client,
                "active_users",
                {
                    str(admin): game_id,
                    str(player): "other-room",
                },
            )

            assert await repo.delete_game(game_id) is True

            assert not await client.exists(f"game:{game_id}")
            assert not await client.exists(f"game_participants:{game_id}")
            assert not await client.exists(f"player:{admin}")
            assert not await client.exists(f"player:{player}")
            assert await client.hget("active_users", str(admin)) is None
            assert (
                await client.hget("active_users", str(player)) == "other-room"
            )
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_remove_player_rejects_non_member() -> None:
    async def scenario() -> None:
        client = await _new_client()
        try:
            repo = _game_repository(client)
            game_id = "gameaaaa"
            admin, stranger = uuid4(), uuid4()

            await _hset(
                client,
                f"game:{game_id}",
                _game_mapping(game_id, admin),
            )
            await client.sadd(f"game_participants:{game_id}", str(admin))
            await _hset(
                client,
                f"player:{stranger}",
                _player_mapping(stranger),
            )
            await _hset(client, "active_users", {str(stranger): "other-room"})

            assert await repo.remove_player(game_id, str(stranger)) is False

            assert await client.exists(f"player:{stranger}")
            assert (
                await client.hget("active_users", str(stranger)) == "other-room"
            )
            assert await client.sismember(
                f"game_participants:{game_id}", str(admin)
            )
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_remove_player_keeps_active_mapping_of_other_room() -> None:
    async def scenario() -> None:
        client = await _new_client()
        try:
            repo = _game_repository(client)
            game_id = "gameaaaa"
            admin, player = uuid4(), uuid4()

            await _hset(
                client,
                f"game:{game_id}",
                _game_mapping(game_id, admin),
            )
            await client.sadd(
                f"game_participants:{game_id}",
                str(admin),
                str(player),
            )
            await _hset(client, f"player:{player}", _player_mapping(player))
            await _hset(client, "active_users", {str(player): "other-room"})

            assert await repo.remove_player(game_id, str(player)) is True

            assert not await client.exists(f"player:{player}")
            assert not await client.sismember(
                f"game_participants:{game_id}", str(player)
            )
            assert (
                await client.hget("active_users", str(player)) == "other-room"
            )
        finally:
            await client.aclose()

    asyncio.run(scenario())
