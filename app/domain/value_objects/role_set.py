from typing import Self
from collections.abc import Iterable

from domain.enums import Role, Topic
from domain.exceptions import DomainException


REQUIRED_ROLES = frozenset({Role.CITIZEN, Role.MAFIA_MEMBER})

SUPPORTED_ROLES = frozenset(
    {
        Role.CITIZEN,
        Role.DOCTOR,
        Role.MAFIA_MEMBER,
        Role.MAFIA_DON,
        Role.SHERIFF,
        Role.PROSTITUTE,
        Role.MANIAC,
    }
)


class RoleSet(frozenset[Role]):
    """
    Набор ролей для игры: без дублей, содержит обязательные роли
    и только реализованные роли
    """

    def __new__(cls, roles: Iterable[Role]) -> Self:
        normalized = frozenset(roles)

        if not normalized:
            raise DomainException(
                Topic.GAME, "Набор ролей не может быть пустым"
            )

        unsupported = normalized - SUPPORTED_ROLES
        if unsupported:
            names = ", ".join(sorted(role.value for role in unsupported))
            raise DomainException(Topic.GAME, f"Неподдерживаемые роли: {names}")

        missing = REQUIRED_ROLES - normalized
        if missing:
            names = ", ".join(sorted(role.value for role in missing))
            raise DomainException(
                Topic.GAME, f"В списке ролей нет необходимых: {names}"
            )

        return super().__new__(cls, normalized)
