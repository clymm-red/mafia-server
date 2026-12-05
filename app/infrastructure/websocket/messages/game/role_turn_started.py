from typing import Self

from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class RoleTurnStartedPayload(BasePayload):
    text: str


class RoleTurnStartedMessage(GameMessage):
    payload: RoleTurnStartedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=RoleTurnStartedPayload(text=text))
