from typing import Self, Literal

from domain.enums import Topic, GameEvent
from infrastructure.websocket.messages.base_message import BaseMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class GameFinishedPayload(BasePayload):
    text: str


class GameFinished(BaseMessage):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.GAME_FINISHED] = GameEvent.GAME_FINISHED
    payload: GameFinishedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=GameFinishedPayload(text=text))
