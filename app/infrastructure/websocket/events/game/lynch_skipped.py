from typing import Self, Literal

from domain.enums import Topic, GameEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.game.payloads import GameTextPayload


class LynchSkipped(BaseEvent):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.LYNCH_SKIPPED] = GameEvent.LYNCH_SKIPPED
    payload: GameTextPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=GameTextPayload(text=text))
