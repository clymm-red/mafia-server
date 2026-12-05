from typing import Self

from infrastructure.websocket.messages.lobby.base import LobbyMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class GameStartedPayload(BasePayload):
    text: str


class GameStartedMessage(LobbyMessage):
    payload: GameStartedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=GameStartedPayload(text=text))
