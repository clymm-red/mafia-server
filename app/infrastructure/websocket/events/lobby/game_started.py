from typing import Self

from infrastructure.websocket.events.lobby.base import LobbyEvent
from infrastructure.websocket.events.base_payload import BasePayload


class GameStartedPayload(BasePayload):
    text: str


class GameStarted(LobbyEvent):
    payload: GameStartedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=GameStartedPayload(text=text))
