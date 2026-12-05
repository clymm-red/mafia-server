from typing import Self

from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class RoleTurnEndedPayload(BasePayload):
    text: str


class RoleTurnEndedMessage(GameMessage):
    payload: RoleTurnEndedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=RoleTurnEndedPayload(text=text))
