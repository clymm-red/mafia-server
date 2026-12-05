from typing import Self

from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class GameFinishedPayload(BasePayload):
    text: str


class GameFinishedMessage(GameMessage):
    payload: GameFinishedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=GameFinishedPayload(text=text))
