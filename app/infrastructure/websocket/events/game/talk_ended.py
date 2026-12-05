from uuid import UUID
from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class TalkEndedPlayerPayload(BasePayload):
    id: UUID
    name: str


class TalkEndedPayload(BasePayload):
    text: str
    player: TalkEndedPlayerPayload


class TalkEnded(GameEvent):
    payload: TalkEndedPayload

    @classmethod
    def create(cls, text: str, player: TalkEndedPlayerPayload) -> Self:
        return cls(payload=TalkEndedPayload(text=text, player=player))
