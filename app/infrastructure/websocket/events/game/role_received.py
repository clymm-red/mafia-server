from typing import Self, Literal

from domain.enums import Role, Topic, GameEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.base_payload import BasePayload


class RoleReceivedPayload(BasePayload):
    text: str
    role: Role


class RoleReceived(BaseEvent):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.ROLE_RECEIVED] = GameEvent.ROLE_RECEIVED
    payload: RoleReceivedPayload

    @classmethod
    def create(cls, text: str, role: Role) -> Self:
        return cls(payload=RoleReceivedPayload(text=text, role=role))
