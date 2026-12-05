from uuid import UUID
from typing import Self

from infrastructure.websocket.events.lobby.base import LobbyEvent
from infrastructure.websocket.events.base_payload import BasePayload


class UserLeftPayload(BasePayload):
    id: UUID
    name: str


class UserLeft(LobbyEvent):
    payload: UserLeftPayload

    @classmethod
    def create(cls, id: UUID, name: str) -> Self:
        return cls(payload=UserLeftPayload(id=id, name=name))
