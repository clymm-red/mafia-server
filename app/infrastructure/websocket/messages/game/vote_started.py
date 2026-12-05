from uuid import UUID
from typing import Self

from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class VoteStartedPlayerPayload(BasePayload):
    id: UUID
    name: str


class VoteStartedPayload(BasePayload):
    text: str
    player: VoteStartedPlayerPayload


class VoteStartedMessage(GameMessage):
    payload: VoteStartedPayload

    @classmethod
    def create(cls, text: str, player: VoteStartedPlayerPayload) -> Self:
        return cls(payload=VoteStartedPayload(text=text, player=player))
