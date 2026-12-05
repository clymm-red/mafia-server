from uuid import UUID
from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class PlayerLynchedPlayerPayload(BasePayload):
    id: UUID
    name: str


class PlayerLynchedPayload(BasePayload):
    text: str
    player: PlayerLynchedPlayerPayload


class PlayerLynched(GameEvent):
    payload: PlayerLynchedPayload

    @classmethod
    def create(cls, text: str, player: PlayerLynchedPlayerPayload) -> Self:
        return cls(payload=PlayerLynchedPayload(text=text, player=player))
