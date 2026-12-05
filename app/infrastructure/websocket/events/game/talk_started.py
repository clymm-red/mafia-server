from typing import Self, Literal

from domain.enums import Topic, GameEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.game.payloads import (
    GameTextPayload,
    GamePlayerRefPayload,
)


class TalkStartedPayload(GameTextPayload):
    player: GamePlayerRefPayload


class TalkStarted(BaseEvent):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.TALK_STARTED] = GameEvent.TALK_STARTED
    payload: TalkStartedPayload

    @classmethod
    def create(cls, text: str, player: GamePlayerRefPayload) -> Self:
        return cls(payload=TalkStartedPayload(text=text, player=player))
