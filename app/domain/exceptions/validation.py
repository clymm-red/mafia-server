from domain.exceptions.app import AppException


class ValidationException(AppException):
    """
    Исключение валидации value object
    """

    def __init__(
        self,
        message: str = "Некорректное значение",
        field: str | None = None,
    ):
        self.field = field
        super().__init__(message)
