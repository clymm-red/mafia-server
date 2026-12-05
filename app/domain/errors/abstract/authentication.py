from abc import ABC

from domain.errors.abstract.base import DomainError


class AuthenticationError(DomainError, ABC):
    """Пользователь не аутентифицирован."""

    status_code = 401
    default_message = "Требуется аутентификация"
