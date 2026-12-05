from domain.errors.abstract.not_found import ModelNotFoundError


class GameParticipantNotFoundError(ModelNotFoundError):
    default_message = "Участник игры не найден"

    def __init__(
        self,
        game_id: str | None = None,
        user_id: str | None = None,
        message: str | None = None,
    ) -> None:
        self.game_id = game_id
        self.user_id = user_id
        if message is None and game_id is not None and user_id is not None:
            message = f"Пользователь {user_id} не найден в игре {game_id}"
        super().__init__(message)
