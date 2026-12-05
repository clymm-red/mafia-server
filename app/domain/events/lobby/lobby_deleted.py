from dataclasses import dataclass

from domain.events.lobby.base import BaseLobbyEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class LobbyDeletedEvent(BaseLobbyEvent):
    """Событие удаления лобби."""
