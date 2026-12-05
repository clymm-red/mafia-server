from domain.exceptions.base import DomainException


class CacheException(DomainException):
    """Непредвиденная ошибка кэша."""

    def __init__(
        self,
        message: str = "Ошибка кэша",
    ) -> None:
        super().__init__(message)
