from uuid import UUID
from typing import Self

from infrastructure.websocket.messages.lobby.base import LobbyMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class UserJoinedPayload(BasePayload):
    id: UUID
    name: str


class UserJoinedMessage(LobbyMessage):
    payload: UserJoinedPayload

    @classmethod
    def create(cls, id: UUID, name: str) -> Self:
        return cls(payload=UserJoinedPayload(id=id, name=name))
