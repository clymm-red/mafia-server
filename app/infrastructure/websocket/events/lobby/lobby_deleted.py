from typing import Self, Literal

from domain.enums import Topic, LobbyEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.base_payload import BasePayload


class LobbyDeletedPayload(BasePayload):
    id: str


class LobbyDeleted(BaseEvent):
    topic: Literal[Topic.LOBBY] = Topic.LOBBY
    event: Literal[LobbyEvent.LOBBY_DELETED] = LobbyEvent.LOBBY_DELETED
    payload: LobbyDeletedPayload

    @classmethod
    def create(cls, id: str) -> Self:
        return cls(payload=LobbyDeletedPayload(id=id))
