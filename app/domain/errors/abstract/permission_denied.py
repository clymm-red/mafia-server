from domain.errors.abstract.base import DomainError


class PermissionDeniedError(DomainError):
    """У пользователя нет прав на действие."""

    status_code = 403
    default_message = "Доступ запрещён"
