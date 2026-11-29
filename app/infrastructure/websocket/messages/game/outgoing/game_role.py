from typing import Self, Literal

from domain.enums import Role, GameEvent
from infrastructure.websocket.messages.base_message import BaseMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class GameRolePayload(BasePayload):
    text: str
    role: Role


class GameRole(BaseMessage):
    event: Literal[GameEvent.ROLE] = GameEvent.ROLE
    payload: GameRolePayload

    @classmethod
    def create(cls, text: str, role: Role) -> Self:
        return cls(payload=GameRolePayload(text=text, role=role))
