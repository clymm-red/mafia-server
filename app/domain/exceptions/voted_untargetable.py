from domain.enums import Topic
from domain.exceptions.domain import DomainException


class VotedUntargetableException(DomainException):
    def __init__(
        self,
        message: str = "Запрещено голосовать за этого игрока",
        context_id: str | None = None,
        user_id: str | None = None,
    ):
        self.context_id = context_id
        self.user_id = user_id
        super().__init__(Topic.GAME, message)
