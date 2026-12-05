from uuid import UUID
from typing import Self

from infrastructure.websocket.events.lobby.base import LobbyEvent
from infrastructure.websocket.events.base_payload import BasePayload


class UserDisconnectedPayload(BasePayload):
    id: UUID
    name: str


class UserDisconnected(LobbyEvent):
    payload: UserDisconnectedPayload

    @classmethod
    def create(cls, id: UUID, name: str) -> Self:
        return cls(payload=UserDisconnectedPayload(id=id, name=name))
