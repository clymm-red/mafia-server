from uuid import UUID
from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class TalkStartedPlayerPayload(BasePayload):
    id: UUID
    name: str


class TalkStartedPayload(BasePayload):
    text: str
    player: TalkStartedPlayerPayload


class TalkStarted(GameEvent):
    payload: TalkStartedPayload

    @classmethod
    def create(cls, text: str, player: TalkStartedPlayerPayload) -> Self:
        return cls(payload=TalkStartedPayload(text=text, player=player))
