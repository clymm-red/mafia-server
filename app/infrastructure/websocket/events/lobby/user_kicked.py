from uuid import UUID
from typing import Self

from infrastructure.websocket.events.lobby.base import LobbyEvent
from infrastructure.websocket.events.base_payload import BasePayload


class UserKickedPayload(BasePayload):
    user_id: UUID


class UserKicked(LobbyEvent):
    payload: UserKickedPayload

    @classmethod
    def create(cls, user_id: UUID) -> Self:
        return cls(payload=UserKickedPayload(user_id=user_id))
