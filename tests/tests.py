from fastapi.testclient import TestClient


def test_login(players):
    assert len(players) == 5
    assert all(player["access_token"] for player in players)
    assert all(player["refresh_token"] for player in players)


def test_register_rejects_short_username(client: TestClient):
    response = client.post(
        "users/register/",
        json={
            "username": "ab",
            "email": "short.name@mafia.local",
            "password": "Validpwd1",
        },
    )

    assert response.status_code == 422, response.text
    body = response.json()
    assert set(body) == {"type", "message"}
    assert body["type"] == "InvalidUsername"


def test_register_rejects_invalid_email(client: TestClient):
    response = client.post(
        "users/register/",
        json={
            "username": "InvalidEmailUser",
            "email": "not-an-email",
            "password": "Validpwd1",
        },
    )

    assert response.status_code == 422, response.text
    body = response.json()
    assert set(body) == {"type", "message"}
    assert body["type"] == "InvalidEmail"
