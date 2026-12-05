from uuid import UUID
from typing import Self

from infrastructure.websocket.messages.lobby.base import LobbyMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class UserDisconnectedPayload(BasePayload):
    id: UUID
    name: str


class UserDisconnectedMessage(LobbyMessage):
    payload: UserDisconnectedPayload

    @classmethod
    def create(cls, id: UUID, name: str) -> Self:
        return cls(payload=UserDisconnectedPayload(id=id, name=name))
