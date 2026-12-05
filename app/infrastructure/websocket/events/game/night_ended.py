from typing import Self, Literal

from domain.enums import Topic, GameEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.game.payloads import (
    GameTextPayload,
    GamePlayerRefPayload,
)


class NightEndedPayload(GameTextPayload):
    dead_players: list[GamePlayerRefPayload]


class NightEnded(BaseEvent):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.NIGHT_ENDED] = GameEvent.NIGHT_ENDED
    payload: NightEndedPayload

    @classmethod
    def create(
        cls, text: str, dead_players: list[GamePlayerRefPayload]
    ) -> Self:
        return cls(
            payload=NightEndedPayload(text=text, dead_players=dead_players)
        )
