from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class GameActionRequestedPayload(BasePayload):
    text: str
    timeout: int


class GameActionRequested(GameEvent):
    payload: GameActionRequestedPayload

    @classmethod
    def create(cls, text: str, timeout: int) -> Self:
        return cls(
            payload=GameActionRequestedPayload(text=text, timeout=timeout)
        )
