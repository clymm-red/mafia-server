from uuid import UUID
from typing import Self

from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class VoteCandidatesAnnouncedPlayerPayload(BasePayload):
    id: UUID
    name: str


class VoteCandidatesAnnouncedPayload(BasePayload):
    text: str
    candidates: list[VoteCandidatesAnnouncedPlayerPayload]


class VoteCandidatesAnnounced(GameEvent):
    payload: VoteCandidatesAnnouncedPayload

    @classmethod
    def create(
        cls,
        text: str,
        candidates: list[VoteCandidatesAnnouncedPlayerPayload],
    ) -> Self:
        return cls(
            payload=VoteCandidatesAnnouncedPayload(
                text=text, candidates=candidates
            )
        )
