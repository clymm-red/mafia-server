from domain.errors.abstract.invalid_action import InvalidActionError


class CannotKickLobbyAdminError(InvalidActionError):
    default_message = "Нельзя кикнуть создателя лобби"

    def __init__(
        self,
        lobby_id: str | None = None,
        message: str | None = None,
    ) -> None:
        self.lobby_id = lobby_id
        super().__init__(message)
