from abc import ABC

from domain.errors.abstract.base import DomainError


class PermissionDeniedError(DomainError, ABC):
    """У пользователя нет прав на действие."""

    status_code = 403
    default_message = "Доступ запрещён"
