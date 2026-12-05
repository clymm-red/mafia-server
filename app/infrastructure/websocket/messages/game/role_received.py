from typing import Self

from domain.enums import Role
from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class RoleReceivedPayload(BasePayload):
    text: str
    role: Role


class RoleReceivedMessage(GameMessage):
    payload: RoleReceivedPayload

    @classmethod
    def create(cls, text: str, role: Role) -> Self:
        return cls(payload=RoleReceivedPayload(text=text, role=role))
