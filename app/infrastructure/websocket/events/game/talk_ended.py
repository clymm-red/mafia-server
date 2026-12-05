from typing import Self, Literal

from domain.enums import Topic, GameEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.game.payloads import (
    GameTextPayload,
    GamePlayerRefPayload,
)


class TalkEndedPayload(GameTextPayload):
    player: GamePlayerRefPayload


class TalkEnded(BaseEvent):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.TALK_ENDED] = GameEvent.TALK_ENDED
    payload: TalkEndedPayload

    @classmethod
    def create(cls, text: str, player: GamePlayerRefPayload) -> Self:
        return cls(payload=TalkEndedPayload(text=text, player=player))
