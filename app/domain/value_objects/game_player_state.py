from dataclasses import dataclass

from domain.value_objects.email import Email
from domain.value_objects.player_ref import PlayerRef


@dataclass(frozen=True, slots=True, kw_only=True)
class GamePlayerState(PlayerRef):
    """Снимок состояния игрока для события состояния игры."""

    email: Email
    is_alive: bool
    is_bot: bool = False
