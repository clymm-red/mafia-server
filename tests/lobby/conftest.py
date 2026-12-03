import json
from typing import Any
from contextlib import contextmanager
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from starlette.testclient import WebSocketTestSession
from starlette.websockets import WebSocketDisconnect

from domain.enums import LobbyEvent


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
        return response.json()["id"]

    def join(self, player: Player, lobby_id: str) -> dict[str, Any]:
        response = self.client.post(
            f"lobbies/{lobby_id}/join",
            headers=self.auth_headers(player),
        )
        assert response.status_code == 200, response.text
        return response.json()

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
        self, session: WebSocketTestSession, event: LobbyEvent
    ) -> dict[str, Any]:
        message = self.receive_event(session)
        assert message["event"] == event, message
        return message

    @contextmanager
    def connect(
        self, lobby_id: str, player: Player
    ) -> Generator[WebSocketTestSession]:
        """Подключает игрока к комнате и вычитывает его собственный
        `UserConnected`, чтобы дальнейшие события шли в известном
        порядке."""
        with self.client.websocket_connect(
            f"rooms/{lobby_id}", headers=self.auth_headers(player)
        ) as session:
            self.expect_event(session, LobbyEvent.USER_CONNECTED)
            yield session

    def expect_socket_closed(self, session: WebSocketTestSession) -> None:
        with pytest.raises(WebSocketDisconnect):
            while True:
                session.receive_text()


@pytest.fixture
def lobby_api(client: TestClient) -> LobbyApi:
    return LobbyApi(client)
