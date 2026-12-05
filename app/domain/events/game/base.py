from uuid import UUID
from dataclasses import dataclass

from domain.events.base import DomainEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class BaseGameEvent(DomainEvent):
    """Базовое доменное событие игры."""

    game_id: str
    recipients: list[UUID] | None = None
    """None — событие для всей комнаты, список — для указанных игроков."""
