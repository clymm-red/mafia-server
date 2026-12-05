from typing import Self

from domain.enums import GameStage
from infrastructure.websocket.events.game.base import GameEvent
from infrastructure.websocket.events.base_payload import BasePayload


class StageChangedPayload(BasePayload):
    new_stage: GameStage
    text: str


class StageChanged(GameEvent):
    payload: StageChangedPayload

    @classmethod
    def create(cls, new_stage: GameStage, text: str) -> Self:
        return cls(payload=StageChangedPayload(new_stage=new_stage, text=text))
