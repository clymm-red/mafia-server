from typing import Self

from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class RoleActionResultSentPayload(BasePayload):
    text: str


class RoleActionResultSentMessage(GameMessage):
    payload: RoleActionResultSentPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=RoleActionResultSentPayload(text=text))
