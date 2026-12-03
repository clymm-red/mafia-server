from contextlib import ExitStack

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from domain.enums import LobbyEvent


def test_join_adds_participant_and_broadcasts_user_joined(
    client: TestClient, lobby_api, players
):
    admin, second = players[0], players[1]
    second_info = lobby_api.get_me(second)
    lobby_id = lobby_api.create(admin)

    with lobby_api.connect(lobby_id, admin) as admin_ws:
        lobby = lobby_api.join(second, lobby_id)

        participant_ids = [
            participant["id"] for participant in lobby["participants"]
        ]
        assert second_info["id"] in participant_ids

        event = lobby_api.expect_event(admin_ws, LobbyEvent.USER_JOINED)
        assert event["payload"] == {
            "id": second_info["id"],
            "name": second_info["name"],
        }


def test_repeated_join_is_idempotent(lobby_api, players):
    admin, second = players[0], players[1]
    second_info = lobby_api.get_me(second)
    lobby_id = lobby_api.create(admin)

    with ExitStack() as stack:
        admin_ws = stack.enter_context(lobby_api.connect(lobby_id, admin))

        lobby_api.join(second, lobby_id)
        lobby_api.expect_event(admin_ws, LobbyEvent.USER_JOINED)

        repeated = lobby_api.join(second, lobby_id)
        participant_ids = [
            participant["id"] for participant in repeated["participants"]
        ]
        assert participant_ids.count(second_info["id"]) == 1

        # Если бы повторный join рассылал UserJoined, следующее событие
        # у админа было бы им, а не подключением по WebSocket.
        stack.enter_context(lobby_api.connect(lobby_id, second))
        event = lobby_api.expect_event(admin_ws, LobbyEvent.USER_CONNECTED)
        assert event["payload"]["id"] == second_info["id"]


def test_leave_removes_participant_and_broadcasts_user_left(
    client: TestClient, redis_client, lobby_api, players
):
    admin, second = players[0], players[1]
    second_info = lobby_api.get_me(second)
    lobby_id = lobby_api.create(admin)

    with ExitStack() as stack:
        admin_ws = stack.enter_context(lobby_api.connect(lobby_id, admin))

        lobby_api.join(second, lobby_id)
        lobby_api.expect_event(admin_ws, LobbyEvent.USER_JOINED)

        second_ws = stack.enter_context(lobby_api.connect(lobby_id, second))
        lobby_api.expect_event(admin_ws, LobbyEvent.USER_CONNECTED)

        lobby_api.leave(second, lobby_id)

        left = lobby_api.expect_event(admin_ws, LobbyEvent.USER_LEFT)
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


def test_leave_revokes_websocket_access(client: TestClient, lobby_api, players):
    admin, second = players[0], players[1]
    lobby_id = lobby_api.create(admin)

    lobby_api.join(second, lobby_id)
    lobby_api.leave(second, lobby_id)

    with pytest.raises(WebSocketDisconnect) as exc_info:
        with client.websocket_connect(
            f"rooms/{lobby_id}",
            headers=lobby_api.auth_headers(second),
        ):
            pass

    assert exc_info.value.code == 4403
