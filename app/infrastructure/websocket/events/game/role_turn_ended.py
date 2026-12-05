from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class RoleTurnEndedPayload(BasePayload):
    text: str


class RoleTurnEnded(GameEvent):
    payload: RoleTurnEndedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=RoleTurnEndedPayload(text=text))
