from dataclasses import dataclass

from domain.value_objects.user_ref import UserRef


@dataclass(frozen=True, slots=True, kw_only=True)
class PlayerRef(UserRef):
    """Ссылка на игрока в игре."""
