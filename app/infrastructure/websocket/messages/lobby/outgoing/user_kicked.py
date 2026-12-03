from uuid import UUID
from typing import Self, Literal

from domain.enums import Topic, LobbyEvent
from infrastructure.websocket.messages.base_message import BaseMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class UserKickedPayload(BasePayload):
    user_id: UUID


class UserKicked(BaseMessage):
    topic: Literal[Topic.LOBBY] = Topic.LOBBY
    event: Literal[LobbyEvent.USER_KICKED] = LobbyEvent.USER_KICKED
    payload: UserKickedPayload

    @classmethod
    def create(cls, user_id: UUID) -> Self:
        return cls(payload=UserKickedPayload(user_id=user_id))
