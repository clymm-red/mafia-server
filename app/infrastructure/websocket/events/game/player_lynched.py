from typing import Self, Literal

from domain.enums import Topic, GameEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.game.payloads import (
    GameTextPayload,
    GamePlayerRefPayload,
)


class PlayerLynchedPayload(GameTextPayload):
    player: GamePlayerRefPayload


class PlayerLynched(BaseEvent):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.PLAYER_LYNCHED] = GameEvent.PLAYER_LYNCHED
    payload: PlayerLynchedPayload

    @classmethod
    def create(cls, text: str, player: GamePlayerRefPayload) -> Self:
        return cls(payload=PlayerLynchedPayload(text=text, player=player))
