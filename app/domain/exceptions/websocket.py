from domain.exceptions.base import DomainException


class WebSocketException(DomainException):
    """Непредвиденная ошибка WebSocket-слоя."""

    def __init__(
        self,
        message: str = "Ошибка WebSocket",
    ) -> None:
        super().__init__(message)
