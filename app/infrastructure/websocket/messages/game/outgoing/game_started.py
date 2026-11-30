from typing import Self, Literal

from domain.enums import GameEvent
from infrastructure.websocket.messages.base_message import BaseMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class GameStartedPayload(BasePayload):
    text: str


class GameStarted(BaseMessage):
    event: Literal[GameEvent.GAME_STARTED] = GameEvent.GAME_STARTED
    payload: GameStartedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=GameStartedPayload(text=text))
