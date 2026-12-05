from typing import Self
from collections.abc import Iterable

from domain.enums import Role
from domain.errors import InvalidRoleSetError


REQUIRED_ROLES = frozenset({Role.CITIZEN, Role.MAFIA_MEMBER})


class RoleSet(frozenset[Role]):
    """
    Набор ролей для игры: без дублей, содержит обязательные роли
    и только реализованные роли
    """

    def __new__(cls, roles: Iterable[Role]) -> Self:
        normalized = frozenset(roles)

        if not normalized:
            raise InvalidRoleSetError("Набор ролей не может быть пустым")

        missing = REQUIRED_ROLES - normalized

        if missing:
            names = ", ".join(sorted(role.value for role in missing))
            raise InvalidRoleSetError(
                f"В списке ролей нет необходимых: {names}"
            )

        return super().__new__(cls, normalized)
