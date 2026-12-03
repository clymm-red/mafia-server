from uuid import UUID
from typing import Self, Literal

from domain.enums import Topic, LobbyEvent
from infrastructure.websocket.messages.base_message import BaseMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class UserJoinedPayload(BasePayload):
    id: UUID
    name: str


class UserJoined(BaseMessage):
    topic: Literal[Topic.LOBBY] = Topic.LOBBY
    event: Literal[LobbyEvent.USER_JOINED] = LobbyEvent.USER_JOINED
    payload: UserJoinedPayload

    @classmethod
    def create(cls, id: UUID, name: str) -> Self:
        return cls(payload=UserJoinedPayload(id=id, name=name))
