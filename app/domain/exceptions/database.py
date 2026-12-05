from domain.exceptions.base import DomainException


class DatabaseException(DomainException):
    """Непредвиденная ошибка базы данных."""

    def __init__(
        self,
        message: str = "Ошибка базы данных",
    ):
        super().__init__(message)
