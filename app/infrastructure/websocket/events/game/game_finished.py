from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class GameFinishedPayload(BasePayload):
    text: str


class GameFinished(GameEvent):
    payload: GameFinishedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=GameFinishedPayload(text=text))
