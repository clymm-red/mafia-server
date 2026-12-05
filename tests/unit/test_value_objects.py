import pytest

from domain.enums import Role
from domain.errors import (
    InvalidEmailError,
    InvalidRoleSetError,
    InvalidUsernameError,
)
from domain.value_objects import Email, RoleSet, Username


class TestUsername:
    def test_keeps_valid_value(self) -> None:
        assert Username("user_1") == "user_1"
        assert Username("abc").__class__ is Username
        assert Username("a" * 32) == "a" * 32

    def test_strips_surrounding_spaces(self) -> None:
        assert Username("  user1  ") == "user1"

    @pytest.mark.parametrize("value", ["ab", "a" * 33, "user name"])
    def test_rejects_invalid_value(self, value: str) -> None:
        with pytest.raises(InvalidUsernameError) as exc_info:
            Username(value)

        assert exc_info.value.type == "InvalidUsername"


class TestEmail:
    def test_keeps_valid_value(self) -> None:
        assert Email("user@example.com") == "user@example.com"
        assert Email("  user@example.com  ") == "user@example.com"

    @pytest.mark.parametrize(
        "value",
        [
            "user",
            "user@",
            "@example.com",
            "user@example",
            "user name@example.com",
            f"{'a' * 250}@example.com",
        ],
    )
    def test_rejects_invalid_value(self, value: str) -> None:
        with pytest.raises(InvalidEmailError) as exc_info:
            Email(value)

        assert exc_info.value.type == "InvalidEmail"


class TestRoleSet:
    def test_normalizes_and_deduplicates(self) -> None:
        role_set = RoleSet(
            [Role.CITIZEN, Role.MAFIA_MEMBER, Role.CITIZEN, Role.DOCTOR]
        )

        assert role_set == frozenset(
            {Role.CITIZEN, Role.MAFIA_MEMBER, Role.DOCTOR}
        )
        assert Role.DOCTOR in role_set

    def test_rejects_empty_set(self) -> None:
        with pytest.raises(InvalidRoleSetError):
            RoleSet([])

    def test_rejects_missing_required_roles(self) -> None:
        with pytest.raises(InvalidRoleSetError):
            RoleSet([Role.CITIZEN])
