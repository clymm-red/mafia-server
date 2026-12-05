from uuid import UUID
from typing import Self

from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class TalkEndedPlayerPayload(BasePayload):
    id: UUID
    name: str


class TalkEndedPayload(BasePayload):
    text: str
    player: TalkEndedPlayerPayload


class TalkEndedMessage(GameMessage):
    payload: TalkEndedPayload

    @classmethod
    def create(cls, text: str, player: TalkEndedPlayerPayload) -> Self:
        return cls(payload=TalkEndedPayload(text=text, player=player))
