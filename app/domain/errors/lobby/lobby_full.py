from domain.errors.abstract.conflict import ConflictError


class LobbyFullError(ConflictError):
    default_message = "В лобби нет свободных мест"

    def __init__(
        self,
        lobby_id: str | None = None,
        user_id: str | None = None,
        message: str | None = None,
    ) -> None:
        self.lobby_id = lobby_id
        self.user_id = user_id
        if message is None and lobby_id is not None:
            message = f"В лобби {lobby_id} нет свободных мест"
        super().__init__(message)
