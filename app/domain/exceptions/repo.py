from domain.enums import Topic
from domain.exceptions.app import AppException


class RepoException(AppException):
    """
    Исключение инфраструктурного слоя
    """

    def __init__(
        self,
        topic: Topic,
        message: str = "Неизвестная ошибка в репозитории",
        context_id: str | None = None,
        user_id: str | None = None,
    ):
        self.context_id = context_id
        self.user_id = user_id
        self.topic = topic
        super().__init__(message)
