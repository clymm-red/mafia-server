from uuid import UUID
from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class NightEndedPlayerPayload(BasePayload):
    id: UUID
    name: str


class NightEndedPayload(BasePayload):
    text: str
    dead_players: list[NightEndedPlayerPayload]


class NightEnded(GameEvent):
    payload: NightEndedPayload

    @classmethod
    def create(
        cls, text: str, dead_players: list[NightEndedPlayerPayload]
    ) -> Self:
        return cls(
            payload=NightEndedPayload(text=text, dead_players=dead_players)
        )
