from dataclasses import dataclass

from domain.enums import Role
from domain.events.game.base import BaseGameEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class RoleReceivedEvent(BaseGameEvent):
    text: str
    role: Role
