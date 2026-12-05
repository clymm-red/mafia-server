from typing import Self

from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class GameActionRequestedPayload(BasePayload):
    text: str
    timeout: int


class GameActionRequestedMessage(GameMessage):
    payload: GameActionRequestedPayload

    @classmethod
    def create(cls, text: str, timeout: int) -> Self:
        return cls(
            payload=GameActionRequestedPayload(text=text, timeout=timeout)
        )
