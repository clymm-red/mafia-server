from uuid import uuid4

from fastapi.testclient import TestClient


PNG_BYTES = (
    b"\x89PNG\r\n\x1a\n"
    b"\x00\x00\x00\rIHDR"
    b"\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
    b"\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01"
    b"\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


def auth_headers(player: dict[str, str]) -> dict[str, str]:
    return {"Authorization": f"Bearer {player['access_token']}"}


def get_user_id(client: TestClient, player: dict[str, str]) -> str:
    response = client.get("users/me", headers=auth_headers(player))
    assert response.status_code == 200, response.text
    user_id: str = response.json()["id"]
    return user_id


def test_anyone_can_get_avatar_without_token(
    client: TestClient, players: list[dict[str, str]]
) -> None:
    owner = players[0]
    user_id = get_user_id(client, owner)

    upload = client.post(
        "users/avatar",
        files={"file": ("avatar.png", PNG_BYTES, "image/png")},
        headers=auth_headers(owner),
    )
    assert upload.status_code == 200, upload.text

    response = client.get(f"users/{user_id}/avatar")
    assert response.status_code == 200
    assert response.content == PNG_BYTES
    assert response.headers["content-type"] == "image/png"

    etag = response.headers.get("etag")
    assert etag is not None

    cached = client.get(
        f"users/{user_id}/avatar", headers={"If-None-Match": etag}
    )
    assert cached.status_code == 304


def test_avatar_not_found_for_unknown_user(client: TestClient) -> None:
    response = client.get(f"users/{uuid4()}/avatar")
    assert response.status_code == 404


def test_current_user_avatar_endpoint_still_works(
    client: TestClient, players: list[dict[str, str]]
) -> None:
    owner = players[0]

    upload = client.post(
        "users/avatar",
        files={"file": ("avatar.png", PNG_BYTES, "image/png")},
        headers=auth_headers(owner),
    )
    assert upload.status_code == 200, upload.text

    response = client.get("users/avatar", headers=auth_headers(owner))
    assert response.status_code == 200
    assert response.content == PNG_BYTES


def test_lobby_participants_have_avatar_url(
    client: TestClient, players: list[dict[str, str]]
) -> None:
    admin = players[0]
    member = players[1]
    admin_id = get_user_id(client, admin)
    member_id = get_user_id(client, member)

    created = client.post(
        "lobbies/",
        json={"maxPlayers": 5},
        headers=auth_headers(admin),
    )
    assert created.status_code == 200, created.text
    lobby_id = created.json()["id"]

    joined = client.post(
        f"lobbies/{lobby_id}/join", headers=auth_headers(member)
    )
    assert joined.status_code == 200, joined.text

    participants = joined.json()["participants"]
    avatar_urls = {
        participant["id"]: participant["avatarUrl"]
        for participant in participants
    }

    assert avatar_urls[admin_id] == f"/users/{admin_id}/avatar"
    assert avatar_urls[member_id] == f"/users/{member_id}/avatar"
