from __future__ import annotations

from typing import TYPE_CHECKING

import redis
from fastapi.testclient import TestClient


if TYPE_CHECKING:
    from conftest import LobbyApi


def test_create_lobby_returns_admin_as_participant(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin = players[0]
    admin_info = lobby_api.get_me(admin)

    lobby_id = lobby_api.create(admin, max_players=3)

    response = client.get(
        f"lobbies/{lobby_id}",
        headers=lobby_api.auth_headers(admin),
    )
    assert response.status_code == 200, response.text

    lobby = response.json()
    assert lobby["id"] == lobby_id
    assert lobby["adminId"] == admin_info["id"]
    assert lobby["maxPlayers"] == 3
    assert lobby["participants"] == [admin_info]


def test_created_lobby_is_listed(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    lobby_id = lobby_api.create(players[0])

    response = client.get("lobbies/")
    assert response.status_code == 200, response.text

    lobby_ids = {lobby["id"] for lobby in response.json()}
    assert lobby_id in lobby_ids


def test_create_lobby_stores_state_in_redis(
    redis_client: redis.Redis,
    lobby_api: LobbyApi,
    players: list[dict[str, str]],
) -> None:
    admin = players[0]
    admin_id = lobby_api.get_me(admin)["id"]

    lobby_id = lobby_api.create(admin)

    assert redis_client.exists(f"lobby:{lobby_id}") == 1
    assert redis_client.sismember(f"lobby_participants:{lobby_id}", admin_id)
    assert redis_client.hget("active_users", admin_id) == lobby_id
