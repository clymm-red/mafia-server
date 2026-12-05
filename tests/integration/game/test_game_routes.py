from uuid import uuid4

from fastapi.testclient import TestClient


def _auth(player: dict[str, str]) -> dict[str, str]:
    return {"authorization": f"Bearer {player['access_token']}"}


def _create_lobby(client: TestClient, player: dict[str, str]) -> str:
    response = client.post(
        "lobbies/",
        json={"max_players": 5},
        headers=_auth(player),
    )
    assert response.status_code == 200, response.text
    lobby_id: str = response.json()["id"]
    return lobby_id


def _room_token(
    client: TestClient, player: dict[str, str], room_id: str
) -> str:
    response = client.post(
        f"rooms/{room_id}/ws-token",
        headers=_auth(player),
    )
    assert response.status_code == 200, response.text
    token: str = response.json()["token"]
    return token


def _action_headers(player: dict[str, str], room_token: str) -> dict[str, str]:
    return {**_auth(player), "x-room-token": room_token}


def test_game_action_requires_auth(client: TestClient) -> None:
    response = client.post(
        "games/unknown/vote",
        json={"targetId": str(uuid4())},
    )

    assert response.status_code == 401, response.text


def test_game_action_requires_room_token(
    client: TestClient, players: list[dict[str, str]]
) -> None:
    response = client.post(
        "games/unknown/vote",
        json={"targetId": str(uuid4())},
        headers=_auth(players[0]),
    )

    assert response.status_code == 403, response.text
    assert response.json()["type"] == "RoomSessionInvalid"


def test_vote_unknown_game_returns_404(
    client: TestClient, players: list[dict[str, str]]
) -> None:
    player = players[0]
    lobby_id = _create_lobby(client, player)
    token = _room_token(client, player, lobby_id)

    response = client.post(
        f"games/{lobby_id}/vote",
        json={"targetId": str(uuid4())},
        headers=_action_headers(player, token),
    )

    assert response.status_code == 404, response.text


def test_end_talk_unknown_game_returns_404(
    client: TestClient, players: list[dict[str, str]]
) -> None:
    player = players[0]
    lobby_id = _create_lobby(client, player)
    token = _room_token(client, player, lobby_id)

    response = client.post(
        f"games/{lobby_id}/end-talk",
        headers=_action_headers(player, token),
    )

    assert response.status_code == 404, response.text


def test_role_action_unknown_game_returns_404(
    client: TestClient, players: list[dict[str, str]]
) -> None:
    player = players[0]
    lobby_id = _create_lobby(client, player)
    token = _room_token(client, player, lobby_id)

    response = client.post(
        f"games/{lobby_id}/role-action",
        json={"targetId": str(uuid4())},
        headers=_action_headers(player, token),
    )

    assert response.status_code == 404, response.text


def test_action_rejects_room_token_from_other_room(
    client: TestClient, players: list[dict[str, str]]
) -> None:
    player = players[0]
    lobby_id = _create_lobby(client, player)
    token = _room_token(client, player, lobby_id)

    response = client.post(
        "games/another-room/vote",
        json={"targetId": str(uuid4())},
        headers=_action_headers(player, token),
    )

    assert response.status_code == 403, response.text
    assert response.json()["type"] == "RoomSessionInvalid"


def test_action_rejects_replaced_room_token(
    client: TestClient, players: list[dict[str, str]]
) -> None:
    player = players[0]
    lobby_id = _create_lobby(client, player)
    old_token = _room_token(client, player, lobby_id)
    _room_token(client, player, lobby_id)

    response = client.post(
        f"games/{lobby_id}/vote",
        json={"targetId": str(uuid4())},
        headers=_action_headers(player, old_token),
    )

    assert response.status_code == 409, response.text
    assert response.json()["type"] == "RoomSessionReplaced"


def test_action_rejects_token_of_another_user(
    client: TestClient, players: list[dict[str, str]]
) -> None:
    first, second = players[0], players[1]
    first_lobby = _create_lobby(client, first)
    first_token = _room_token(client, first, first_lobby)

    second_lobby = _create_lobby(client, second)
    _room_token(client, second, second_lobby)

    response = client.post(
        f"games/{second_lobby}/vote",
        json={"targetId": str(uuid4())},
        headers=_action_headers(second, first_token),
    )

    assert response.status_code == 403, response.text


def test_leave_unknown_game_returns_404(
    client: TestClient, players: list[dict[str, str]]
) -> None:
    response = client.post(
        "games/unknown/leave",
        headers=_auth(players[0]),
    )

    assert response.status_code == 404, response.text
