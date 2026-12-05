from typing import Self, Literal

from domain.enums import Topic, GameEvent
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.game.payloads import (
    GameTextPayload,
    GamePlayerRefPayload,
)


class VoteCandidatesAnnouncedPayload(GameTextPayload):
    candidates: list[GamePlayerRefPayload]


class VoteCandidatesAnnounced(BaseEvent):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.VOTE_CANDIDATES_ANNOUNCED] = (
        GameEvent.VOTE_CANDIDATES_ANNOUNCED
    )
    payload: VoteCandidatesAnnouncedPayload

    @classmethod
    def create(cls, text: str, candidates: list[GamePlayerRefPayload]) -> Self:
        return cls(
            payload=VoteCandidatesAnnouncedPayload(
                text=text, candidates=candidates
            )
        )
