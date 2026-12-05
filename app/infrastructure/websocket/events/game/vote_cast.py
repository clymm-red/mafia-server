from uuid import UUID
from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class VoteCastPlayerPayload(BasePayload):
    id: UUID
    name: str


class VoteCastPayload(BasePayload):
    text: str
    player: VoteCastPlayerPayload
    target: VoteCastPlayerPayload


class VoteCast(GameEvent):
    payload: VoteCastPayload

    @classmethod
    def create(
        cls,
        text: str,
        player: VoteCastPlayerPayload,
        target: VoteCastPlayerPayload,
    ) -> Self:
        return cls(
            payload=VoteCastPayload(text=text, player=player, target=target)
        )
