from typing import Self, Literal

from domain.enums import Topic, LobbyEvent
from infrastructure.websocket.messages.base_message import BaseMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class LobbyDeletedPayload(BasePayload):
    id: str


class LobbyDeleted(BaseMessage):
    topic: Literal[Topic.LOBBY] = Topic.LOBBY
    event: Literal[LobbyEvent.LOBBY_DELETED] = LobbyEvent.LOBBY_DELETED
    payload: LobbyDeletedPayload

    @classmethod
    def create(cls, id: str) -> Self:
        return cls(payload=LobbyDeletedPayload(id=id))
