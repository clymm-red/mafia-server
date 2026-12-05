from typing import Self, Literal

from domain.enums import Topic, GameEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.base_payload import BasePayload


class GameActionRequestPayload(BasePayload):
    text: str
    timeout: int


class GameActionRequest(BaseEvent):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.ACTION_REQUEST] = GameEvent.ACTION_REQUEST
    payload: GameActionRequestPayload

    @classmethod
    def create(cls, text: str, timeout: int) -> Self:
        return cls(payload=GameActionRequestPayload(text=text, timeout=timeout))
