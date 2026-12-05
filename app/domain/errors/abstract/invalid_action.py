from domain.errors.abstract.base import DomainError


class InvalidActionError(DomainError):
    """Действие недопустимо в текущих условиях."""

    status_code = 400
    default_message = "Недопустимое действие"
