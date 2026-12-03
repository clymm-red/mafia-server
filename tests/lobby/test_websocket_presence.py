from contextlib import ExitStack

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from domain.enums import LobbyEvent


def test_connect_broadcasts_user_connected_to_existing_members(
    lobby_api, players
):
    admin, second = players[0], players[1]
    second_info = lobby_api.get_me(second)
    lobby_id = lobby_api.create(admin)
    lobby_api.join(second, lobby_id)

    with ExitStack() as stack:
        admin_ws = stack.enter_context(lobby_api.connect(lobby_id, admin))

        stack.enter_context(lobby_api.connect(lobby_id, second))

        event = lobby_api.expect_event(admin_ws, LobbyEvent.USER_CONNECTED)
        assert event["payload"] == {
            "id": second_info["id"],
            "name": second_info["name"],
        }


def test_disconnect_broadcasts_user_disconnected(
    client: TestClient, redis_client, lobby_api, players
):
    admin, second = players[0], players[1]
    second_info = lobby_api.get_me(second)
    lobby_id = lobby_api.create(admin)
    lobby_api.join(second, lobby_id)

    with ExitStack() as stack:
        admin_ws = stack.enter_context(lobby_api.connect(lobby_id, admin))

        with lobby_api.connect(lobby_id, second):
            lobby_api.expect_event(admin_ws, LobbyEvent.USER_CONNECTED)

        event = lobby_api.expect_event(admin_ws, LobbyEvent.USER_DISCONNECTED)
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


def test_connect_without_join_is_rejected(
    client: TestClient, lobby_api, players
):
    admin, outsider = players[0], players[1]
    lobby_id = lobby_api.create(admin)

    with pytest.raises(WebSocketDisconnect) as exc_info:
        with client.websocket_connect(
            f"rooms/{lobby_id}",
            headers=lobby_api.auth_headers(outsider),
        ):
            pass

    assert exc_info.value.code == 4403
