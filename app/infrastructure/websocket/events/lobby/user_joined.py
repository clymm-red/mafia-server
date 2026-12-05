from uuid import UUID
from typing import Self

from infrastructure.websocket.events.lobby.base import LobbyEvent
from infrastructure.websocket.events.base_payload import BasePayload


class UserJoinedPayload(BasePayload):
    id: UUID
    name: str


class UserJoined(LobbyEvent):
    payload: UserJoinedPayload

    @classmethod
    def create(cls, id: UUID, name: str) -> Self:
        return cls(payload=UserJoinedPayload(id=id, name=name))
