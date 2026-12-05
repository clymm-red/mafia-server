from __future__ import annotations

from uuid import uuid4
from typing import TYPE_CHECKING
from contextlib import ExitStack

import redis
from fastapi.testclient import TestClient


if TYPE_CHECKING:
    from conftest import LobbyApi


def test_join_adds_participant_and_broadcasts_user_joined(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin, second = players[0], players[1]
    second_info = lobby_api.get_me(second)
    lobby_id = lobby_api.create(admin)

    with lobby_api.connect(lobby_id, admin) as admin_ws:
        lobby = lobby_api.join(second, lobby_id)

        participant_ids = [
            participant["id"] for participant in lobby["participants"]
        ]
        assert second_info["id"] in participant_ids

        event = lobby_api.expect_event(admin_ws, "UserJoined")
        assert event["payload"] == {
            "id": second_info["id"],
            "name": second_info["name"],
        }


def test_repeated_join_is_idempotent(
    lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin, second = players[0], players[1]
    second_info = lobby_api.get_me(second)
    lobby_id = lobby_api.create(admin)

    with ExitStack() as stack:
        admin_ws = stack.enter_context(lobby_api.connect(lobby_id, admin))

        lobby_api.join(second, lobby_id)
        lobby_api.expect_event(admin_ws, "UserJoined")

        repeated = lobby_api.join(second, lobby_id)
        participant_ids = [
            participant["id"] for participant in repeated["participants"]
        ]
        assert participant_ids.count(second_info["id"]) == 1

        # Если бы повторный join рассылал UserJoinedMessage, следующее событие
        # у админа было бы им, а не подключением по WebSocket.
        stack.enter_context(lobby_api.connect(lobby_id, second))
        event = lobby_api.expect_event(admin_ws, "UserConnected")
        assert event["payload"]["id"] == second_info["id"]


def test_leave_removes_participant_and_broadcasts_user_left(
    client: TestClient,
    redis_client: redis.Redis,
    lobby_api: LobbyApi,
    players: list[dict[str, str]],
) -> None:
    admin, second = players[0], players[1]
    second_info = lobby_api.get_me(second)
    lobby_id = lobby_api.create(admin)

    with ExitStack() as stack:
        admin_ws = stack.enter_context(lobby_api.connect(lobby_id, admin))

        lobby_api.join(second, lobby_id)
        lobby_api.expect_event(admin_ws, "UserJoined")

        second_ws = stack.enter_context(lobby_api.connect(lobby_id, second))
        lobby_api.expect_event(admin_ws, "UserConnected")

        lobby_api.leave(second, lobby_id)

        left = lobby_api.expect_event(admin_ws, "UserLeft")
        assert left["payload"] == {
            "id": second_info["id"],
            "name": second_info["name"],
        }
        lobby_api.expect_socket_closed(second_ws)

    response = client.get(
        f"lobbies/{lobby_id}",
        headers=lobby_api.auth_headers(admin),
    )
    assert response.status_code == 200, response.text

    participant_ids = [
        participant["id"] for participant in response.json()["participants"]
    ]
    assert second_info["id"] not in participant_ids
    assert not redis_client.hexists("active_users", second_info["id"])


def test_join_unknown_lobby_returns_404(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    response = client.post(
        f"lobbies/{uuid4().hex[:8]}/join",
        headers=lobby_api.auth_headers(players[0]),
    )

    assert response.status_code == 404, response.text
    assert response.json()["type"] == "LobbyNotFound"


def test_join_full_lobby_returns_409(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin, second = players[0], players[1]
    lobby_id = lobby_api.create(admin, max_players=1)

    response = client.post(
        f"lobbies/{lobby_id}/join",
        headers=lobby_api.auth_headers(second),
    )

    assert response.status_code == 409, response.text
    assert response.json()["type"] == "LobbyFull"


def test_join_while_in_another_lobby_returns_409(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    first, second = players[0], players[1]
    first_lobby_id = lobby_api.create(first)
    lobby_api.create(second)

    response = client.post(
        f"lobbies/{first_lobby_id}/join",
        headers=lobby_api.auth_headers(second),
    )

    assert response.status_code == 409, response.text
    assert response.json()["type"] == "UserAlreadyInLobby"


def test_leave_unknown_lobby_returns_404(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    response = client.post(
        f"lobbies/{uuid4().hex[:8]}/leave",
        headers=lobby_api.auth_headers(players[0]),
    )

    assert response.status_code == 404, response.text
    assert response.json()["type"] == "LobbyNotFound"


def test_leave_without_membership_returns_404(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin, outsider = players[0], players[1]
    lobby_id = lobby_api.create(admin)

    response = client.post(
        f"lobbies/{lobby_id}/leave",
        headers=lobby_api.auth_headers(outsider),
    )

    assert response.status_code == 404, response.text
    assert response.json()["type"] == "UserNotInLobby"


def test_leave_revokes_websocket_access(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin, second = players[0], players[1]
    lobby_id = lobby_api.create(admin)

    lobby_api.join(second, lobby_id)
    token = lobby_api.issue_room_token(second, lobby_id)
    lobby_api.leave(second, lobby_id)

    with lobby_api.connect_with_token(lobby_id, token) as session:
        lobby_api.expect_socket_closed_with_code(session, 4401)
