import pytest

from domain.enums import Role
from domain.exceptions import DomainException, ValidationException
from domain.value_objects import Email, RoleSet, Username


class TestUsername:
    def test_keeps_valid_value(self):
        assert Username("user_1") == "user_1"
        assert Username("abc").__class__ is Username
        assert Username("a" * 32) == "a" * 32

    def test_strips_surrounding_spaces(self):
        assert Username("  user1  ") == "user1"

    @pytest.mark.parametrize("value", ["ab", "a" * 33, "user name"])
    def test_rejects_invalid_value(self, value):
        with pytest.raises(ValidationException) as exc_info:
            Username(value)

        assert exc_info.value.field == "username"


class TestEmail:
    def test_keeps_valid_value(self):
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
    def test_rejects_invalid_value(self, value):
        with pytest.raises(ValidationException) as exc_info:
            Email(value)

        assert exc_info.value.field == "email"


class TestRoleSet:
    def test_normalizes_and_deduplicates(self):
        role_set = RoleSet(
            [Role.CITIZEN, Role.MAFIA_MEMBER, Role.CITIZEN, Role.DOCTOR]
        )

        assert role_set == frozenset(
            {Role.CITIZEN, Role.MAFIA_MEMBER, Role.DOCTOR}
        )
        assert Role.DOCTOR in role_set

    def test_rejects_empty_set(self):
        with pytest.raises(DomainException):
            RoleSet([])

    def test_rejects_missing_required_roles(self):
        with pytest.raises(DomainException):
            RoleSet([Role.CITIZEN])

    def test_rejects_unsupported_roles(self):
        with pytest.raises(DomainException):
            RoleSet([Role.CITIZEN, Role.MAFIA_MEMBER, Role.DEPUTY_SHERIFF])
