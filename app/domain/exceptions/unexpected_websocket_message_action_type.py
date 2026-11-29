from domain.enums import Topic
from domain.exceptions.domain import DomainException


class UnexpectedWebSocketMessageActionType(DomainException):
    def __init__(
        self,
        provided: str | None = None,
        expected: str | None = None,
    ):
        message: str = (
            f"Неверный ActionType: получен {provided}, ожидался {expected}"
        )
        super().__init__(Topic.GAME, message)
