from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class RoleTurnStartedPayload(BasePayload):
    text: str


class RoleTurnStarted(GameEvent):
    payload: RoleTurnStartedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=RoleTurnStartedPayload(text=text))
