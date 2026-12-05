from domain.errors.abstract.conflict import ConflictError


class ActionAlreadyPerformedError(ConflictError):
    default_message = "Действие уже выполнено"

    def __init__(
        self,
        lobby_id: str | None = None,
        user_id: str | None = None,
        message: str | None = None,
    ) -> None:
        self.lobby_id = lobby_id
        self.user_id = user_id
        super().__init__(message)
