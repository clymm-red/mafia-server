from uuid import UUID
from dataclasses import dataclass

from domain.events.base import DomainEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class UserConnectedEvent(DomainEvent):
    lobby_id: str
    user_id: UUID
    username: str
