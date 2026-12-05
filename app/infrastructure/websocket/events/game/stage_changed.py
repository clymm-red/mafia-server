from typing import Self, Literal

from domain.enums import Topic, GameEvent, GameStage
from infrastructure.websocket.events.base_event import BaseEvent
from infrastructure.websocket.events.base_payload import BasePayload


class StageChangedPayload(BasePayload):
    new_stage: GameStage
    text: str


class StageChanged(BaseEvent):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.STAGE_CHANGED] = GameEvent.STAGE_CHANGED
    payload: StageChangedPayload

    @classmethod
    def create(cls, new_stage: GameStage, text: str) -> Self:
        return cls(payload=StageChangedPayload(new_stage=new_stage, text=text))
