from domain.enums import Topic
from domain.exceptions.domain import DomainException


class LobbyNotReadyException(DomainException):
    def __init__(
        self,
        message: str | None = None,
        context_id: str | None = None,
    ):
        message = message or (f"Не все игроки лобби {context_id} подключены")
        self.context_id = context_id
        super().__init__(Topic.LOBBY, message)
