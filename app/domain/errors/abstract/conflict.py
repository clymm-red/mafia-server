from domain.errors.abstract.base import DomainError


class ConflictError(DomainError):
    """Действие конфликтует с текущим состоянием."""

    status_code = 409
    default_message = "Конфликт состояния"
