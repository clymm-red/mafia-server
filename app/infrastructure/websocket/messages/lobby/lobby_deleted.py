from typing import Self

from infrastructure.websocket.messages.lobby.base import LobbyMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class LobbyDeletedPayload(BasePayload):
    id: str


class LobbyDeletedMessage(LobbyMessage):
    payload: LobbyDeletedPayload

    @classmethod
    def create(cls, id: str) -> Self:
        return cls(payload=LobbyDeletedPayload(id=id))
