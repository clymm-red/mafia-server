from uuid import UUID
from dataclasses import dataclass

from domain.value_objects.username import Username


@dataclass(frozen=True, slots=True, kw_only=True)
class UserRef:
    """Ссылка на пользователя: идентификатор и имя."""

    id: UUID
    username: Username
