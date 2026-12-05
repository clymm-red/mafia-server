from typing import Self, Literal

from domain.enums import Topic, GameEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.game.payloads import (
    GameTextPayload,
    GamePlayerRefPayload,
)


class VoteCastPayload(GameTextPayload):
    player: GamePlayerRefPayload
    target: GamePlayerRefPayload


class VoteCast(BaseEvent):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.VOTE_CAST] = GameEvent.VOTE_CAST
    payload: VoteCastPayload

    @classmethod
    def create(
        cls,
        text: str,
        player: GamePlayerRefPayload,
        target: GamePlayerRefPayload,
    ) -> Self:
        return cls(
            payload=VoteCastPayload(text=text, player=player, target=target)
        )
