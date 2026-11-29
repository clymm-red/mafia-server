from domain.enums import Topic
from domain.exceptions.repo import RepoException


class UserNotInLobbyException(RepoException):
    def __init__(
        self,
        message: str | None = None,
        context_id: str | None = None,
        user_id: str | None = None,
    ):
        message = message or f"Пользователя {user_id} нет в лобби {context_id}"
        self.context_id = context_id
        self.user_id = user_id
        super().__init__(Topic.LOBBY, message, context_id, user_id)
