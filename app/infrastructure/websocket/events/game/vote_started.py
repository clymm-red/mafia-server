from uuid import UUID
from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class VoteStartedPlayerPayload(BasePayload):
    id: UUID
    name: str


class VoteStartedPayload(BasePayload):
    text: str
    player: VoteStartedPlayerPayload


class VoteStarted(GameEvent):
    payload: VoteStartedPayload

    @classmethod
    def create(cls, text: str, player: VoteStartedPlayerPayload) -> Self:
        return cls(payload=VoteStartedPayload(text=text, player=player))
