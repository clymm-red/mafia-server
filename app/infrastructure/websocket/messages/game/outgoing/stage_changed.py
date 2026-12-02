from typing import Self, Literal

from domain.enums import Topic, GameEvent, GameStage
from infrastructure.websocket.messages.base_message import BaseMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class StageChangedPayload(BasePayload):
    new_stage: GameStage
    text: str


class StageChanged(BaseMessage):
    topic: Literal[Topic.GAME] = Topic.GAME
    event: Literal[GameEvent.STAGE_CHANGED] = GameEvent.STAGE_CHANGED
    payload: StageChangedPayload

    @classmethod
    def create(cls, new_stage: GameStage, text: str) -> Self:
        return cls(payload=StageChangedPayload(new_stage=new_stage, text=text))
