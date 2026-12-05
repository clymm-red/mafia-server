from uuid import UUID
from typing import Self

from infrastructure.websocket.messages.lobby.base import LobbyMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class UserLeftPayload(BasePayload):
    id: UUID
    name: str


class UserLeftMessage(LobbyMessage):
    payload: UserLeftPayload

    @classmethod
    def create(cls, id: UUID, name: str) -> Self:
        return cls(payload=UserLeftPayload(id=id, name=name))
