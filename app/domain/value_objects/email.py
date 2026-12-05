import re
from typing import Self

from domain.errors import InvalidEmailError


EMAIL_MAX_LENGTH = 254

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Email(str):
    """
    Адрес электронной почты
    """

    def __new__(cls, value: str) -> Self:
        normalized = value.strip()

        if len(normalized) > EMAIL_MAX_LENGTH:
            raise InvalidEmailError(
                f"Email не должен быть длиннее {EMAIL_MAX_LENGTH} символов"
            )

        if not _EMAIL_PATTERN.fullmatch(normalized):
            raise InvalidEmailError("Некорректный формат email")

        return super().__new__(cls, normalized)
