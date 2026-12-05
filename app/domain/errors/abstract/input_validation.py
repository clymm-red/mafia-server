from domain.errors.abstract.base import DomainError


class InputValidationError(DomainError):
    """Входные данные не прошли валидацию."""

    status_code = 422
    default_message = "Некорректные входные данные"
