from dataclasses import dataclass

from domain.enums import GameStage
from domain.events.game.base import BaseGameEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class StageChangedEvent(BaseGameEvent):
    new_stage: GameStage
    text: str
