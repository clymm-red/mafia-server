from uuid import UUID
from typing import Self, Literal

from domain.enums import Topic, LobbyEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.base_payload import BasePayload


class UserConnectedPayload(BasePayload):
    id: UUID
    name: str


class UserConnected(BaseEvent):
    topic: Literal[Topic.LOBBY] = Topic.LOBBY
    event: Literal[LobbyEvent.USER_CONNECTED] = LobbyEvent.USER_CONNECTED
    payload: UserConnectedPayload

    @classmethod
    def create(cls, id: UUID, name: str) -> Self:
        return cls(payload=UserConnectedPayload(id=id, name=name))
