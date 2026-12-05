from abc import ABC

from domain.errors.abstract.base import DomainError


class ModelNotFoundError(DomainError, ABC):
    """Модель или ресурс не найден."""

    status_code = 404
    default_message = "Ресурс не найден"
