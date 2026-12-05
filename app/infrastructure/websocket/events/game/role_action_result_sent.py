from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class RoleActionResultSentPayload(BasePayload):
    text: str


class RoleActionResultSent(GameEvent):
    payload: RoleActionResultSentPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=RoleActionResultSentPayload(text=text))
