from dataclasses import dataclass

from domain.value_objects import UserRef
from domain.events.lobby.base import BaseLobbyEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class UserDisconnectedEvent(BaseLobbyEvent):
    user: UserRef
