from domain.enums import Topic
from domain.exceptions.domain import DomainException


class LobbyParticipantNotFoundException(DomainException):
    def __init__(
        self,
        message: str | None = None,
        context_id: str | None = None,
        user_id: str | None = None,
    ):
        message = message or (
            f"Пользователь {user_id} не найден в лобби {context_id}"
        )
        self.context_id = context_id
        self.user_id = user_id
        super().__init__(Topic.LOBBY, message)
