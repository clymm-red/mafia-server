from domain.errors.abstract.not_found import ModelNotFoundError


class LobbyParticipantNotFoundError(ModelNotFoundError):
    default_message = "Участник лобби не найден"

    def __init__(
        self,
        lobby_id: str | None = None,
        user_id: str | None = None,
        message: str | None = None,
    ) -> None:
        self.lobby_id = lobby_id
        self.user_id = user_id
        if message is None and lobby_id is not None and user_id is not None:
            message = f"Пользователь {user_id} не найден в лобби {lobby_id}"
        super().__init__(message)
