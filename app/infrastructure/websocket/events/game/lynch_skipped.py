from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class LynchSkippedPayload(BasePayload):
    text: str


class LynchSkipped(GameEvent):
    payload: LynchSkippedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=LynchSkippedPayload(text=text))
