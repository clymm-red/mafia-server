from domain.errors.abstract.conflict import ConflictError


class LobbyNotReadyError(ConflictError):
    default_message = "Не все игроки лобби подключены"

    def __init__(
        self,
        lobby_id: str | None = None,
        message: str | None = None,
    ) -> None:
        self.lobby_id = lobby_id
        if message is None and lobby_id is not None:
            message = f"Не все игроки лобби {lobby_id} подключены"
        super().__init__(message)
