from uuid import uuid4

from fastapi.testclient import TestClient


ROLE_SET = ["MafiaMember", "Citizen", "Doctor"]


def test_start_game_forbidden_for_non_admin(
    client: TestClient, lobby_api, players
):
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
    client: TestClient, lobby_api, players
):
    admin, second = players[0], players[1]
    lobby_id = lobby_api.create(admin)
    lobby_api.join(second, lobby_id)

    response = client.post(
        f"lobbies/{lobby_id}/start",
        json={"roleSet": ROLE_SET},
        headers=lobby_api.auth_headers(admin),
    )

    assert response.status_code == 409, response.text


def test_start_game_unknown_lobby(client: TestClient, lobby_api, players):
    response = client.post(
        f"lobbies/{uuid4().hex[:8]}/start",
        json={"roleSet": ROLE_SET},
        headers=lobby_api.auth_headers(players[0]),
    )

    assert response.status_code == 404, response.text


def test_kick_is_not_implemented(client: TestClient, lobby_api, players):
    lobby_id = lobby_api.create(players[0])

    response = client.post(
        f"lobbies/{lobby_id}/kick",
        json={"targetId": str(uuid4())},
        headers=lobby_api.auth_headers(players[1]),
    )

    assert response.status_code == 501, response.text
