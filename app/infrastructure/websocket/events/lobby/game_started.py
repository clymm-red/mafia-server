from typing import Self, Literal

from domain.enums import Topic, LobbyEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.base_payload import BasePayload


class GameStartedPayload(BasePayload):
    text: str


class GameStarted(BaseEvent):
    topic: Literal[Topic.LOBBY] = Topic.LOBBY
    event: Literal[LobbyEvent.GAME_STARTED] = LobbyEvent.GAME_STARTED
    payload: GameStartedPayload

    @classmethod
    def create(cls, text: str) -> Self:
        return cls(payload=GameStartedPayload(text=text))
