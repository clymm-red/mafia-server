from dataclasses import dataclass

from domain.value_objects import PlayerRef
from domain.events.game.base import BaseGameEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class VoteCastEvent(BaseGameEvent):
    text: str
    player: PlayerRef
    target: PlayerRef
