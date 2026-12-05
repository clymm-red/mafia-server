from domain.exceptions import DomainException


class StorageException(DomainException):
    """Непредвиденная ошибка файлового хранилища."""

    def __init__(
        self,
        message: str = "Ошибка файлового хранилища",
    ):
        super().__init__(message)
