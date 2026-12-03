from dataclasses import dataclass

from domain.events.base import DomainEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class GameStartedEvent(DomainEvent):
    lobby_id: str
    text: str
