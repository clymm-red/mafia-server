from uuid import UUID
from typing import Self

from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class TalkStartedPlayerPayload(BasePayload):
    id: UUID
    name: str


class TalkStartedPayload(BasePayload):
    text: str
    player: TalkStartedPlayerPayload


class TalkStartedMessage(GameMessage):
    payload: TalkStartedPayload

    @classmethod
    def create(cls, text: str, player: TalkStartedPlayerPayload) -> Self:
        return cls(payload=TalkStartedPayload(text=text, player=player))
