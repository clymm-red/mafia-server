from domain.exceptions import DomainException


class WebSocketException(DomainException):
    """Непредвиденная ошибка WebSocket-слоя."""

    def __init__(
        self,
        message: str = "Ошибка WebSocket",
    ):
        super().__init__(message)
