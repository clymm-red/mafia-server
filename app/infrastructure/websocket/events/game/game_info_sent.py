from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class GameInfoSentPayload(BasePayload):
    text: str


class GameInfoSent(GameEvent):
    payload: GameInfoSentPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=GameInfoSentPayload(text=text))
