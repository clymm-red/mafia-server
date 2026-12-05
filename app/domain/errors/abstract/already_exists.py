from abc import ABC

from domain.errors.abstract.base import DomainError


class ModelAlreadyExistsError(DomainError, ABC):
    """Модель или ресурс уже существует."""

    status_code = 409
    default_message = "Ресурс уже существует"
