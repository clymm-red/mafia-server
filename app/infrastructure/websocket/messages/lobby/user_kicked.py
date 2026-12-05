from uuid import UUID
from typing import Self

from infrastructure.websocket.messages.lobby.base import LobbyMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class UserKickedPayload(BasePayload):
    user_id: UUID


class UserKickedMessage(LobbyMessage):
    payload: UserKickedPayload

    @classmethod
    def create(cls, user_id: UUID) -> Self:
        return cls(payload=UserKickedPayload(user_id=user_id))
