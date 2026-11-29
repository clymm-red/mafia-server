import re
from typing import Self

from domain.exceptions import ValidationException


EMAIL_MAX_LENGTH = 254

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Email(str):
    """
    Адрес электронной почты
    """

    def __new__(cls, value: str) -> Self:
        normalized = value.strip()

        if len(normalized) > EMAIL_MAX_LENGTH:
            raise ValidationException(
                f"Email не должен быть длиннее {EMAIL_MAX_LENGTH} символов",
                field="email",
            )

        if not _EMAIL_PATTERN.fullmatch(normalized):
            raise ValidationException(
                "Некорректный формат email",
                field="email",
            )

        return super().__new__(cls, normalized)
