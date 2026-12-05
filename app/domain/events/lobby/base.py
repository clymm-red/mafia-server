from dataclasses import dataclass

from domain.events.base import DomainEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class BaseLobbyEvent(DomainEvent):
    """Базовое доменное событие лобби."""

    lobby_id: str
