import json
from typing import Any
from contextlib import contextmanager
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from starlette.testclient import WebSocketTestSession
from starlette.websockets import WebSocketDisconnect


type Player = dict[str, str]


class LobbyApi:
    """Обёртки над HTTP/WS API лобби для интеграционных тестов."""

    def __init__(self, client: TestClient) -> None:
        self.client = client

    @staticmethod
    def auth_headers(player: Player) -> dict[str, str]:
        return {"authorization": f"Bearer {player['access_token']}"}

    def get_me(self, player: Player) -> dict[str, Any]:
        response = self.client.get(
            "users/me", headers=self.auth_headers(player)
        )
        assert response.status_code == 200, response.text
        return response.json()

    def create(self, player: Player, max_players: int = 5) -> str:
        response = self.client.post(
            "lobbies/",
            json={"max_players": max_players},
            headers=self.auth_headers(player),
        )
        assert response.status_code == 200, response.text
        lobby_id: str = response.json()["id"]
        return lobby_id

    def join(self, player: Player, lobby_id: str) -> dict[str, Any]:
        response = self.client.post(
            f"lobbies/{lobby_id}/join",
            headers=self.auth_headers(player),
        )
        assert response.status_code == 200, response.text
        return response.json()

    def issue_room_token(self, player: Player, room_id: str) -> str:
        response = self.client.post(
            f"rooms/{room_id}/ws-token",
            headers=self.auth_headers(player),
        )
        assert response.status_code == 200, response.text
        token: str = response.json()["token"]
        return token

    def connect_with_token(
        self, room_id: str, token: str
    ) -> WebSocketTestSession:
        return self.client.websocket_connect(
            f"rooms/{room_id}",
            subprotocols=["room-token", token],
        )

    def leave(self, player: Player, lobby_id: str) -> dict[str, Any]:
        response = self.client.post(
            f"lobbies/{lobby_id}/leave",
            headers=self.auth_headers(player),
        )
        assert response.status_code == 200, response.text
        return response.json()

    def receive_event(self, session: WebSocketTestSession) -> dict[str, Any]:
        return json.loads(session.receive_text())

    def expect_event(
        self, session: WebSocketTestSession, event: str
    ) -> dict[str, Any]:
        message = self.receive_event(session)
        assert message["event"] == event, message
        return message

    @contextmanager
    def connect(
        self, lobby_id: str, player: Player
    ) -> Generator[WebSocketTestSession]:
        """Подключает игрока к комнате и вычитывает его собственный
        `UserConnectedMessage`, чтобы дальнейшие события шли в известном
        порядке."""
        token = self.issue_room_token(player, lobby_id)
        with self.connect_with_token(lobby_id, token) as session:
            self.expect_event(session, "UserConnected")
            yield session

    def expect_socket_closed(self, session: WebSocketTestSession) -> None:
        with pytest.raises(WebSocketDisconnect):
            while True:
                session.receive_text()

    def expect_socket_closed_with_code(
        self, session: WebSocketTestSession, code: int
    ) -> None:
        with pytest.raises(WebSocketDisconnect) as exc_info:
            while True:
                session.receive_text()
        assert exc_info.value.code == code


@pytest.fixture
def lobby_api(client: TestClient) -> LobbyApi:
    return LobbyApi(client)
