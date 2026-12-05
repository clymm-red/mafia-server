from typing import Self

from domain.enums import GameStage
from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class StageChangedPayload(BasePayload):
    new_stage: GameStage
    text: str


class StageChangedMessage(GameMessage):
    payload: StageChangedPayload

    @classmethod
    def create(cls, new_stage: GameStage, text: str) -> Self:
        return cls(payload=StageChangedPayload(new_stage=new_stage, text=text))
