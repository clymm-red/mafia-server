from uuid import UUID
from typing import Self

from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class PlayerLynchedPlayerPayload(BasePayload):
    id: UUID
    name: str


class PlayerLynchedPayload(BasePayload):
    text: str
    player: PlayerLynchedPlayerPayload


class PlayerLynchedMessage(GameMessage):
    payload: PlayerLynchedPayload

    @classmethod
    def create(cls, text: str, player: PlayerLynchedPlayerPayload) -> Self:
        return cls(payload=PlayerLynchedPayload(text=text, player=player))
