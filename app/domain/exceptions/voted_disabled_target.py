from domain.enums import Topic
from domain.exceptions.domain import DomainException


class VotedDisabledTargetException(DomainException):
    def __init__(
        self,
        message: str = "Невозможно проголосовать за выбранного игрока",
    ):
        super().__init__(Topic.GAME, message)
