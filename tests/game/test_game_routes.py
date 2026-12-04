from uuid import uuid4

from fastapi.testclient import TestClient


def _auth(player: dict[str, str]) -> dict[str, str]:
    return {"authorization": f"Bearer {player['access_token']}"}


def test_game_action_requires_auth(client: TestClient):
    response = client.post(
        "games/unknown/vote",
        json={"targetId": str(uuid4())},
    )

    assert response.status_code == 401, response.text


def test_vote_unknown_game_returns_404(client: TestClient, players):
    response = client.post(
        "games/unknown/vote",
        json={"targetId": str(uuid4())},
        headers=_auth(players[0]),
    )

    assert response.status_code == 404, response.text


def test_end_talk_unknown_game_returns_404(client: TestClient, players):
    response = client.post(
        "games/unknown/end-talk",
        headers=_auth(players[0]),
    )

    assert response.status_code == 404, response.text


def test_leave_unknown_game_returns_404(client: TestClient, players):
    response = client.post(
        "games/unknown/leave",
        headers=_auth(players[0]),
    )

    assert response.status_code == 404, response.text
