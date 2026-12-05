from dataclasses import dataclass

from domain.events.lobby.base import BaseLobbyEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class GameStartedEvent(BaseLobbyEvent):
    text: str
