from dataclasses import dataclass

from domain.events.base import DomainEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class LobbyDeletedEvent(DomainEvent):
    lobby_id: str
