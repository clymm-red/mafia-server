from typing import Self

from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class LynchSkippedPayload(BasePayload):
    text: str


class LynchSkippedMessage(GameMessage):
    payload: LynchSkippedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=LynchSkippedPayload(text=text))
