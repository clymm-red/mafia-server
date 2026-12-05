from typing import Self

from domain.enums import Role
from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class RoleReceivedPayload(BasePayload):
    text: str
    role: Role


class RoleReceived(GameEvent):
    payload: RoleReceivedPayload

    @classmethod
    def create(cls, text: str, role: Role) -> Self:
        return cls(payload=RoleReceivedPayload(text=text, role=role))
