from domain.exceptions.base import DomainException


class StorageException(DomainException):
    """Непредвиденная ошибка файлового хранилища."""

    def __init__(
        self,
        message: str = "Ошибка файлового хранилища",
    ) -> None:
        super().__init__(message)
