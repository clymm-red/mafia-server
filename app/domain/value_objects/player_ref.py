from uuid import UUID
from dataclasses import dataclass

from domain.value_objects.username import Username


@dataclass(frozen=True, slots=True, kw_only=True)
class PlayerRef:
    """Ссылка на игрока: идентификатор и имя пользователя."""

    id: UUID
    username: Username
