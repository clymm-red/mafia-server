from __future__ import annotations

from typing import TYPE_CHECKING
from contextlib import ExitStack

import redis
from fastapi.testclient import TestClient


if TYPE_CHECKING:
    from conftest import LobbyApi


def test_admin_leave_deletes_lobby_and_notifies_members(
    client: TestClient,
    redis_client: redis.Redis,
    lobby_api: LobbyApi,
    players: list[dict[str, str]],
) -> None:
    admin, second = players[0], players[1]
    lobby_id = lobby_api.create(admin)
    lobby_api.join(second, lobby_id)

    with ExitStack() as stack:
        admin_ws = stack.enter_context(lobby_api.connect(lobby_id, admin))
        second_ws = stack.enter_context(lobby_api.connect(lobby_id, second))

        # Подключение второго участника уже прошло, но его событие ещё
        # лежит в очереди админа — вычитываем, чтобы дальше проверять
        # именно LobbyDeletedMessage.
        lobby_api.expect_event(admin_ws, "UserConnected")

        lobby_api.leave(admin, lobby_id)

        admin_deleted = lobby_api.expect_event(admin_ws, "LobbyDeleted")
        second_deleted = lobby_api.expect_event(second_ws, "LobbyDeleted")

        assert admin_deleted["payload"] == {"id": lobby_id}
        assert second_deleted["payload"] == {"id": lobby_id}

        lobby_api.expect_socket_closed(admin_ws)
        lobby_api.expect_socket_closed(second_ws)

    assert not redis_client.exists(f"lobby:{lobby_id}")
    assert not redis_client.exists(f"lobby_participants:{lobby_id}")
    assert redis_client.hlen("active_users") == 0

    response = client.get(
        f"lobbies/{lobby_id}",
        headers=lobby_api.auth_headers(admin),
    )
    assert response.status_code == 404, response.text
