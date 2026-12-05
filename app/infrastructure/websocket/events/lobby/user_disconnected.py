from uuid import UUID
from typing import Self, Literal

from domain.enums import Topic, LobbyEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.base_payload import BasePayload


class UserDisconnectedPayload(BasePayload):
    id: UUID
    name: str


class UserDisconnected(BaseEvent):
    topic: Literal[Topic.LOBBY] = Topic.LOBBY
    event: Literal[LobbyEvent.USER_DISCONNECTED] = LobbyEvent.USER_DISCONNECTED
    payload: UserDisconnectedPayload

    @classmethod
    def create(cls, id: UUID, name: str) -> Self:
        return cls(payload=UserDisconnectedPayload(id=id, name=name))
