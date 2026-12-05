from uuid import UUID
from typing import Self

from infrastructure.websocket.events.lobby.base import LobbyEvent
from infrastructure.websocket.events.base_payload import BasePayload


class UserConnectedPayload(BasePayload):
    id: UUID
    name: str


class UserConnected(LobbyEvent):
    payload: UserConnectedPayload

    @classmethod
    def create(cls, id: UUID, name: str) -> Self:
        return cls(payload=UserConnectedPayload(id=id, name=name))
