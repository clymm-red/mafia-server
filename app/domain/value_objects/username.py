import re
from typing import Self

from domain.exceptions import ValidationException


USERNAME_MIN_LENGTH = 3
USERNAME_MAX_LENGTH = 32

_WHITESPACE = re.compile(r"\s")


class Username(str):
    """
    Имя пользователя: строка длиной 3-32 символа без пробелов
    """

    def __new__(cls, value: str) -> Self:
        normalized = value.strip()
        length = len(normalized)

        if not USERNAME_MIN_LENGTH <= length <= USERNAME_MAX_LENGTH:
            raise ValidationException(
                "Имя пользователя должно содержать от "
                f"{USERNAME_MIN_LENGTH} до {USERNAME_MAX_LENGTH} символов",
                field="username",
            )

        if _WHITESPACE.search(normalized):
            raise ValidationException(
                "Имя пользователя не должно содержать пробелов",
                field="username",
            )

        return super().__new__(cls, normalized)
