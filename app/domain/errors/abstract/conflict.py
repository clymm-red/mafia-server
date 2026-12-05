from abc import ABC

from domain.errors.abstract.base import DomainError


class ConflictError(DomainError, ABC):
    """Действие конфликтует с текущим состоянием."""

    status_code = 409
    default_message = "Конфликт состояния"
