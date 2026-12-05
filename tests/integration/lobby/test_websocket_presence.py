from __future__ import annotations

from typing import TYPE_CHECKING
from contextlib import ExitStack

import redis
from fastapi.testclient import TestClient


if TYPE_CHECKING:
    from conftest import LobbyApi


def test_connect_broadcasts_user_connected_to_existing_members(
    lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin, second = players[0], players[1]
    second_info = lobby_api.get_me(second)
    lobby_id = lobby_api.create(admin)
    lobby_api.join(second, lobby_id)

    with ExitStack() as stack:
        admin_ws = stack.enter_context(lobby_api.connect(lobby_id, admin))

        stack.enter_context(lobby_api.connect(lobby_id, second))

        event = lobby_api.expect_event(admin_ws, "UserConnected")
        assert event["payload"] == {
            "id": second_info["id"],
            "name": second_info["name"],
        }


def test_disconnect_broadcasts_user_disconnected(
    client: TestClient,
    redis_client: redis.Redis,
    lobby_api: LobbyApi,
    players: list[dict[str, str]],
) -> None:
    admin, second = players[0], players[1]
    second_info = lobby_api.get_me(second)
    lobby_id = lobby_api.create(admin)
    lobby_api.join(second, lobby_id)

    with ExitStack() as stack:
        admin_ws = stack.enter_context(lobby_api.connect(lobby_id, admin))

        with lobby_api.connect(lobby_id, second):
            lobby_api.expect_event(admin_ws, "UserConnected")

        event = lobby_api.expect_event(admin_ws, "UserDisconnected")
        assert event["payload"] == {
            "id": second_info["id"],
            "name": second_info["name"],
        }

    # Отключение WebSocket не выводит игрока из лобби.
    response = client.get(
        f"lobbies/{lobby_id}",
        headers=lobby_api.auth_headers(admin),
    )
    assert response.status_code == 200, response.text

    participant_ids = [
        participant["id"] for participant in response.json()["participants"]
    ]
    assert second_info["id"] in participant_ids
    assert redis_client.hget("active_users", second_info["id"]) == lobby_id


def test_connect_without_membership_is_rejected(
    client: TestClient,
    redis_client: redis.Redis,
    lobby_api: LobbyApi,
    players: list[dict[str, str]],
) -> None:
    outsider = players[1]
    outsider_info = lobby_api.get_me(outsider)
    lobby_id = lobby_api.create(outsider)
    token = lobby_api.issue_room_token(outsider, lobby_id)

    # Токен ещё валиден, но членство в комнате уже потеряно.
    redis_client.hdel("active_users", outsider_info["id"])

    with lobby_api.connect_with_token(lobby_id, token) as session:
        lobby_api.expect_socket_closed_with_code(session, 4403)
