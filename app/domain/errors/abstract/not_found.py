from domain.errors.abstract.base import DomainError


class ModelNotFoundError(DomainError):
    """Модель или ресурс не найден."""

    status_code = 404
    default_message = "Ресурс не найден"
