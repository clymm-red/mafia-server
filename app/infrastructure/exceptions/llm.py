from domain.exceptions import DomainException


class LLMException(DomainException):
    """Непредвиденная ошибка LLM-сервиса."""

    def __init__(
        self,
        message: str = "Ошибка LLM-сервиса",
    ):
        super().__init__(message)
