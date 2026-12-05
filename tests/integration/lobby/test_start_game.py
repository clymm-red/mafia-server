from __future__ import annotations

from uuid import uuid4
from typing import TYPE_CHECKING

from fastapi.testclient import TestClient


if TYPE_CHECKING:
    from conftest import LobbyApi


ROLE_SET = ["MafiaMember", "Citizen", "Doctor"]


def test_start_game_forbidden_for_non_admin(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin, second = players[0], players[1]
    lobby_id = lobby_api.create(admin)
    lobby_api.join(second, lobby_id)

    response = client.post(
        f"lobbies/{lobby_id}/start",
        json={"roleSet": ROLE_SET},
        headers=lobby_api.auth_headers(second),
    )

    assert response.status_code == 403, response.text


def test_start_game_requires_all_players_connected(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    admin, second = players[0], players[1]
    lobby_id = lobby_api.create(admin)
    lobby_api.join(second, lobby_id)

    response = client.post(
        f"lobbies/{lobby_id}/start",
        json={"roleSet": ROLE_SET},
        headers=lobby_api.auth_headers(admin),
    )

    assert response.status_code == 409, response.text


def test_start_game_unknown_lobby(
    client: TestClient, lobby_api: LobbyApi, players: list[dict[str, str]]
) -> None:
    response = client.post(
        f"lobbies/{uuid4().hex[:8]}/start",
        json={"roleSet": ROLE_SET},
        headers=lobby_api.auth_headers(players[0]),
    )

    assert response.status_code == 404, response.text
