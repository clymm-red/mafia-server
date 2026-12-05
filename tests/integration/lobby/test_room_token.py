from __future__ import annotations

from typing import TYPE_CHECKING

import redis
from fastapi.testclient import TestClient


if TYPE_CHECKING:
    from conftest import LobbyApi


def test_issue_room_token_requires_membership(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin, outsider = players[0], players[1]
    lobby_id = lobby_api.create(admin)

    response = client.post(
        f"rooms/{lobby_id}/ws-token",
        headers=lobby_api.auth_headers(outsider),
    )

    assert response.status_code == 403, response.text
    assert response.json()["type"] == "RoomAccessDenied"


def test_issue_room_token_stores_jti(
    redis_client: redis.Redis,
    lobby_api: LobbyApi,
    players: list[dict[str, str]],
) -> None:
    admin = players[0]
    admin_info = lobby_api.get_me(admin)
    lobby_id = lobby_api.create(admin)

    token = lobby_api.issue_room_token(admin, lobby_id)

    assert token
    stored = redis_client.hgetall(f"room_token:{admin_info['id']}")
    assert stored["room_id"] == lobby_id
    assert stored["jti"]
    assert redis_client.sismember(
        f"room_token_users:{lobby_id}", admin_info["id"]
    )

    ttl = redis_client.ttl(f"room_token:{admin_info['id']}")
    assert 0 < ttl <= 60 * 60 * 24


def test_ws_requires_room_token(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin = players[0]
    lobby_id = lobby_api.create(admin)

    with client.websocket_connect(f"rooms/{lobby_id}") as session:
        lobby_api.expect_socket_closed_with_code(session, 4401)


def test_ws_accepts_room_token_header(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin = players[0]
    lobby_id = lobby_api.create(admin)
    token = lobby_api.issue_room_token(admin, lobby_id)

    with client.websocket_connect(
        f"rooms/{lobby_id}",
        headers={"x-room-token": token},
    ) as session:
        lobby_api.expect_event(session, "UserConnected")


def test_ws_rejects_invalid_room_token(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin = players[0]
    lobby_id = lobby_api.create(admin)

    with lobby_api.connect_with_token(lobby_id, "not-a-jwt") as session:
        lobby_api.expect_socket_closed_with_code(session, 4401)


def test_ws_rejects_room_token_from_other_room(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin, second = players[0], players[1]
    first_lobby = lobby_api.create(admin)
    second_lobby = lobby_api.create(second)
    second_token = lobby_api.issue_room_token(second, second_lobby)

    with lobby_api.connect_with_token(first_lobby, second_token) as session:
        lobby_api.expect_socket_closed_with_code(session, 4401)


def test_ws_rejects_replaced_room_token(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin = players[0]
    lobby_id = lobby_api.create(admin)
    old_token = lobby_api.issue_room_token(admin, lobby_id)
    lobby_api.issue_room_token(admin, lobby_id)

    with lobby_api.connect_with_token(lobby_id, old_token) as session:
        lobby_api.expect_socket_closed_with_code(session, 4401)


def test_ws_takeover_closes_old_connection_with_4001(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin = players[0]
    lobby_id = lobby_api.create(admin)

    with lobby_api.connect(lobby_id, admin) as old_session:
        new_token = lobby_api.issue_room_token(admin, lobby_id)

        with lobby_api.connect_with_token(lobby_id, new_token) as new_session:
            lobby_api.expect_socket_closed_with_code(old_session, 4001)
            assert new_session is not None


def test_leave_deletes_room_token(
    redis_client: redis.Redis,
    lobby_api: LobbyApi,
    players: list[dict[str, str]],
) -> None:
    admin, second = players[0], players[1]
    second_info = lobby_api.get_me(second)
    lobby_id = lobby_api.create(admin)
    lobby_api.join(second, lobby_id)
    lobby_api.issue_room_token(second, lobby_id)

    assert redis_client.exists(f"room_token:{second_info['id']}")

    lobby_api.leave(second, lobby_id)

    assert not redis_client.exists(f"room_token:{second_info['id']}")
    assert not redis_client.sismember(
        f"room_token_users:{lobby_id}", second_info["id"]
    )


def test_kick_deletes_room_token(
    client: TestClient,
    redis_client: redis.Redis,
    lobby_api: LobbyApi,
    players: list[dict[str, str]],
) -> None:
    admin, target = players[0], players[1]
    target_info = lobby_api.get_me(target)
    lobby_id = lobby_api.create(admin)
    lobby_api.join(target, lobby_id)
    lobby_api.issue_room_token(target, lobby_id)

    response = client.post(
        f"lobbies/{lobby_id}/kick",
        json={"targetId": target_info["id"]},
        headers=lobby_api.auth_headers(admin),
    )
    assert response.status_code == 200, response.text

    assert not redis_client.exists(f"room_token:{target_info['id']}")
    assert not redis_client.sismember(
        f"room_token_users:{lobby_id}", target_info["id"]
    )


def test_lobby_deletion_deletes_all_room_tokens(
    redis_client: redis.Redis,
    lobby_api: LobbyApi,
    players: list[dict[str, str]],
) -> None:
    admin, second = players[0], players[1]
    admin_info = lobby_api.get_me(admin)
    second_info = lobby_api.get_me(second)
    lobby_id = lobby_api.create(admin)
    lobby_api.join(second, lobby_id)
    lobby_api.issue_room_token(admin, lobby_id)
    lobby_api.issue_room_token(second, lobby_id)

    lobby_api.leave(admin, lobby_id)

    assert not redis_client.exists(f"room_token:{admin_info['id']}")
    assert not redis_client.exists(f"room_token:{second_info['id']}")
    assert not redis_client.exists(f"room_token_users:{lobby_id}")


def test_logout_deletes_room_token(
    client: TestClient,
    redis_client: redis.Redis,
    lobby_api: LobbyApi,
    players: list[dict[str, str]],
) -> None:
    admin = players[0]
    admin_info = lobby_api.get_me(admin)
    lobby_id = lobby_api.create(admin)
    lobby_api.issue_room_token(admin, lobby_id)

    assert redis_client.exists(f"room_token:{admin_info['id']}")

    response = client.post(
        "users/logout",
        headers=lobby_api.auth_headers(admin),
    )
    assert response.status_code == 200, response.text

    assert not redis_client.exists(f"room_token:{admin_info['id']}")
    assert not redis_client.sismember(
        f"room_token_users:{lobby_id}", admin_info["id"]
    )
