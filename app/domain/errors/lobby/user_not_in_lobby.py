from domain.errors.abstract.not_found import ModelNotFoundError


class UserNotInLobbyError(ModelNotFoundError):
    default_message = "Пользователь не находится в лобби"

    def __init__(
        self,
        lobby_id: str | None = None,
        user_id: str | None = None,
        message: str | None = None,
    ) -> None:
        self.lobby_id = lobby_id
        self.user_id = user_id
        if message is None and lobby_id is not None and user_id is not None:
            message = f"Пользователя {user_id} нет в лобби {lobby_id}"
        super().__init__(message)
