from domain.exceptions.app import AppException


class DomainException(AppException):
    """
    Исключение доменной логики
    """

    def __init__(self, message: str = "Произошла неизвестная ошибка"):
        super().__init__(message)
