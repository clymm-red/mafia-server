from uuid import UUID
from typing import Self, Literal

from domain.enums import Topic, LobbyEvent
from infrastructure.websocket.messages.base_message import BaseMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class UserLeftPayload(BasePayload):
    id: UUID
    name: str


class UserLeft(BaseMessage):
    topic: Literal[Topic.LOBBY] = Topic.LOBBY
    event: Literal[LobbyEvent.USER_LEFT] = LobbyEvent.USER_LEFT
    payload: UserLeftPayload

    @classmethod
    def create(cls, id: UUID, name: str) -> Self:
        return cls(payload=UserLeftPayload(id=id, name=name))
