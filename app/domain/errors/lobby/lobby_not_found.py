from domain.errors.abstract.not_found import ModelNotFoundError


class LobbyNotFoundError(ModelNotFoundError):
    default_message = "Лобби не найдено"

    def __init__(
        self,
        lobby_id: str | None = None,
        message: str | None = None,
    ) -> None:
        self.lobby_id = lobby_id
        if message is None and lobby_id is not None:
            message = f"Лобби {lobby_id} не найдено"
        super().__init__(message)
