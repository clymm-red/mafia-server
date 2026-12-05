from dataclasses import dataclass

from domain.events.game.base import BaseGameEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class RoleTurnStartedEvent(BaseGameEvent):
    text: str
