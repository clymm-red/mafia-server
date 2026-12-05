from typing import Self, Literal

from domain.enums import Topic, GameEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.base_payload import BasePayload


class GameInfoPayload(BasePayload):
    text: str


class GameInfo(BaseEvent):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.INFO] = GameEvent.INFO
    payload: GameInfoPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=GameInfoPayload(text=text))
