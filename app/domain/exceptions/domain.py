from domain.enums import Topic
from domain.exceptions.app import AppException


class DomainException(AppException):
    """
    Исключение доменной логики
    """

    def __init__(
        self,
        topic: Topic,
        message: str = "Произошла неизвестная ошибка",
    ):
        self.topic = topic
        super().__init__(message)
