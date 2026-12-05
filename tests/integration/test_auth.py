from uuid import uuid4

from fastapi.testclient import TestClient


PASSWORD = "Validpwd1"


def _unique_username(prefix: str = "auth") -> str:
    return f"{prefix}_{uuid4().hex[:8]}"


def _register(
    client: TestClient,
    username: str,
    password: str = PASSWORD,
    email: str | None = None,
) -> dict:
    response = client.post(
        "users/register",
        json={
            "username": username,
            "email": email or f"{username}@mafia.local",
            "password": password,
        },
    )
    assert response.status_code == 200, response.text
    return response.json()


def _auth_headers(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


def test_register_returns_tokens_and_sets_cookie(client: TestClient) -> None:
    username = _unique_username()

    payload = _register(client, username)

    assert payload["accessToken"]
    assert client.cookies.get("refreshToken")


def test_login_with_wrong_password_returns_401(client: TestClient) -> None:
    username = _unique_username()
    _register(client, username)

    response = client.post(
        "users/login",
        data={"username": username, "password": "Wrongpwd1"},
    )

    assert response.status_code == 401, response.text
    body = response.json()
    assert set(body) == {"type", "message"}
    assert body["type"] == "InvalidCredentials"


def test_login_with_unknown_user_returns_401(client: TestClient) -> None:
    response = client.post(
        "users/login",
        data={"username": _unique_username(), "password": PASSWORD},
    )

    assert response.status_code == 401, response.text
    body = response.json()
    assert set(body) == {"type", "message"}
    assert body["type"] == "InvalidCredentials"


def test_register_rejects_short_username(client: TestClient) -> None:
    response = client.post(
        "users/register",
        json={
            "username": "ab",
            "email": f"{_unique_username()}@mafia.local",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 422, response.text
    body = response.json()
    assert set(body) == {"type", "message"}
    assert body["type"] == "InvalidUsername"


def test_register_rejects_invalid_email(client: TestClient) -> None:
    response = client.post(
        "users/register",
        json={
            "username": _unique_username(),
            "email": "not-an-email",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 422, response.text
    body = response.json()
    assert set(body) == {"type", "message"}
    assert body["type"] == "InvalidEmail"


def test_duplicate_register_returns_409(client: TestClient) -> None:
    username = _unique_username()
    _register(client, username)

    response = client.post(
        "users/register",
        json={
            "username": username,
            "email": f"other_{username}@mafia.local",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 409, response.text
    body = response.json()
    assert set(body) == {"type", "message"}
    assert body["type"] == "UserAlreadyExists"


def test_refresh_without_cookie_returns_401(client: TestClient) -> None:
    client.cookies.clear()

    response = client.post("users/refresh")

    assert response.status_code == 401, response.text


def test_refresh_with_invalid_cookie_returns_401(client: TestClient) -> None:
    client.cookies.clear()
    client.cookies.set("refreshToken", "invalid", path="/users/refresh")

    response = client.post("users/refresh")

    assert response.status_code == 401, response.text


def test_refresh_returns_new_access_token(client: TestClient) -> None:
    username = _unique_username()
    _register(client, username)

    response = client.post("users/refresh")

    assert response.status_code == 200, response.text
    assert response.json()["accessToken"]


def test_me_returns_registered_user(client: TestClient) -> None:
    username = _unique_username()
    payload = _register(client, username)

    response = client.get(
        "users/me", headers=_auth_headers(payload["accessToken"])
    )

    assert response.status_code == 200, response.text
    assert response.json()["name"] == username


def test_me_with_invalid_token_returns_401(client: TestClient) -> None:
    response = client.get("users/me", headers=_auth_headers("not-a-jwt"))

    assert response.status_code == 401, response.text
    body = response.json()
    assert set(body) == {"type", "message"}
    assert body["type"] == "InvalidToken"


def test_room_is_returned_after_creating_lobby(
    client: TestClient, players: list[dict[str, str]]
) -> None:
    admin = players[0]

    created = client.post(
        "lobbies/",
        json={"maxPlayers": 5},
        headers=_auth_headers(admin["access_token"]),
    )
    assert created.status_code == 200, created.text
    lobby_id = created.json()["id"]

    response = client.get(
        "users/room", headers=_auth_headers(admin["access_token"])
    )

    assert response.status_code == 200, response.text
    assert response.json() == {"roomId": lobby_id, "isLobby": True}


def test_room_is_null_when_user_is_not_in_room(client: TestClient) -> None:
    username = _unique_username()
    payload = _register(client, username)

    response = client.get(
        "users/room", headers=_auth_headers(payload["accessToken"])
    )

    assert response.status_code == 200, response.text
    assert response.json() is None
