from __future__ import annotations

from uuid import UUID, uuid4
from typing import TYPE_CHECKING
from contextlib import ExitStack

import redis
from httpx2 import Response
from fastapi.testclient import TestClient


if TYPE_CHECKING:
    from conftest import LobbyApi


def _kick(
    client: TestClient,
    lobby_api: LobbyApi,
    player: dict[str, str],
    lobby_id: str,
    target_id: str | UUID,
) -> Response:
    return client.post(
        f"lobbies/{lobby_id}/kick",
        json={"targetId": str(target_id)},
        headers=lobby_api.auth_headers(player),
    )


def test_admin_kick_removes_participant_and_notifies_everyone(
    client: TestClient,
    redis_client: redis.Redis,
    lobby_api: LobbyApi,
    players: list[dict[str, str]],
) -> None:
    admin, target, third = players[0], players[1], players[2]
    target_info = lobby_api.get_me(target)
    third_info = lobby_api.get_me(third)
    lobby_id = lobby_api.create(admin)

    lobby_api.join(target, lobby_id)
    lobby_api.join(third, lobby_id)

    with ExitStack() as stack:
        admin_ws = stack.enter_context(lobby_api.connect(lobby_id, admin))
        target_ws = stack.enter_context(lobby_api.connect(lobby_id, target))
        third_ws = stack.enter_context(lobby_api.connect(lobby_id, third))

        # Вычитываем накопленные события подключений.
        lobby_api.expect_event(admin_ws, "UserConnected")
        lobby_api.expect_event(admin_ws, "UserConnected")
        lobby_api.expect_event(target_ws, "UserConnected")

        response = _kick(
            client,
            lobby_api,
            admin,
            lobby_id,
            target_info["id"],
        )

        assert response.status_code == 200, response.text
        assert response.json() == {"userId": target_info["id"]}

        expected_payload = {"userId": target_info["id"]}
        for session in (admin_ws, target_ws, third_ws):
            event = lobby_api.expect_event(session, "UserKicked")
            assert event["payload"] == expected_payload

        lobby_api.expect_socket_closed(target_ws)

    lobby_response = client.get(
        f"lobbies/{lobby_id}",
        headers=lobby_api.auth_headers(admin),
    )
    assert lobby_response.status_code == 200, lobby_response.text

    participant_ids = [
        participant["id"]
        for participant in lobby_response.json()["participants"]
    ]
    assert target_info["id"] not in participant_ids
    assert set(participant_ids) == {
        lobby_api.get_me(admin)["id"],
        third_info["id"],
    }
    assert not redis_client.hexists("active_users", target_info["id"])
    assert redis_client.hexists("active_users", third_info["id"])

    with client.websocket_connect(f"rooms/{lobby_id}") as session:
        lobby_api.expect_socket_closed_with_code(session, 4401)


def test_non_admin_cannot_kick(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin, attacker, target = players[0], players[1], players[2]
    target_info = lobby_api.get_me(target)
    lobby_id = lobby_api.create(admin)

    lobby_api.join(attacker, lobby_id)
    lobby_api.join(target, lobby_id)

    response = _kick(
        client,
        lobby_api,
        attacker,
        lobby_id,
        target_info["id"],
    )

    assert response.status_code == 403, response.text

    lobby_response = client.get(
        f"lobbies/{lobby_id}",
        headers=lobby_api.auth_headers(admin),
    )
    participant_ids = [
        participant["id"]
        for participant in lobby_response.json()["participants"]
    ]
    assert target_info["id"] in participant_ids


def test_admin_cannot_kick_self(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin = players[0]
    admin_info = lobby_api.get_me(admin)
    lobby_id = lobby_api.create(admin)

    response = _kick(
        client,
        lobby_api,
        admin,
        lobby_id,
        admin_info["id"],
    )

    assert response.status_code == 400, response.text


def test_kick_unknown_participant(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin = players[0]
    lobby_id = lobby_api.create(admin)

    response = _kick(
        client,
        lobby_api,
        admin,
        lobby_id,
        uuid4(),
    )

    assert response.status_code == 404, response.text


def test_kick_unknown_lobby(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    response = _kick(
        client,
        lobby_api,
        players[0],
        uuid4().hex[:8],
        uuid4(),
    )

    assert response.status_code == 404, response.text
