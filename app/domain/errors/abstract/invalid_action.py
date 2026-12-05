from abc import ABC

from domain.errors.abstract.base import DomainError


class InvalidActionError(DomainError, ABC):
    """Действие недопустимо в текущих условиях."""

    status_code = 400
    default_message = "Недопустимое действие"
