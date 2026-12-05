from domain.exceptions.base import DomainException


class ConfigurationException(DomainException):
    """Непредвиденная ошибка конфигурации приложения."""

    def __init__(
        self,
        message: str = "Ошибка конфигурации приложения",
    ) -> None:
        super().__init__(message)
