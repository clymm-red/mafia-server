from typing import Self, Literal

from domain.enums import Topic, GameEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.game.payloads import (
    GameTextPayload,
    GamePlayerRefPayload,
)


class VoteStartedPayload(GameTextPayload):
    player: GamePlayerRefPayload


class VoteStarted(BaseEvent):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.VOTE_STARTED] = GameEvent.VOTE_STARTED
    payload: VoteStartedPayload

    @classmethod
    def create(cls, text: str, player: GamePlayerRefPayload) -> Self:
        return cls(payload=VoteStartedPayload(text=text, player=player))
