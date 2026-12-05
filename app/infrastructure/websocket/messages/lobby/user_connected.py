from uuid import UUID
from typing import Self

from infrastructure.websocket.messages.lobby.base import LobbyMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class UserConnectedPayload(BasePayload):
    id: UUID
    name: str


class UserConnectedMessage(LobbyMessage):
    payload: UserConnectedPayload

    @classmethod
    def create(cls, id: UUID, name: str) -> Self:
        return cls(payload=UserConnectedPayload(id=id, name=name))
