from uuid import UUID
from typing import Self

from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class NightEndedPlayerPayload(BasePayload):
    id: UUID
    name: str


class NightEndedPayload(BasePayload):
    text: str
    dead_players: list[NightEndedPlayerPayload]


class NightEndedMessage(GameMessage):
    payload: NightEndedPayload

    @classmethod
    def create(
        cls, text: str, dead_players: list[NightEndedPlayerPayload]
    ) -> Self:
        return cls(
            payload=NightEndedPayload(text=text, dead_players=dead_players)
        )
