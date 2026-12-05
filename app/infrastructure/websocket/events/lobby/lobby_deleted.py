from typing import Self

from infrastructure.websocket.events.lobby.base import LobbyEvent
from infrastructure.websocket.events.base_payload import BasePayload


class LobbyDeletedPayload(BasePayload):
    id: str


class LobbyDeleted(LobbyEvent):
    payload: LobbyDeletedPayload

    @classmethod
    def create(cls, id: str) -> Self:
        return cls(payload=LobbyDeletedPayload(id=id))
