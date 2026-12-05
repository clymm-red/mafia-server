from domain.errors.abstract.not_found import ModelNotFoundError


class GameNotFoundError(ModelNotFoundError):
    default_message = "Игра не найдена"

    def __init__(
        self,
        game_id: str | None = None,
        message: str | None = None,
    ) -> None:
        self.game_id = game_id
        if message is None and game_id is not None:
            message = f"Игра {game_id} не найдена"
        super().__init__(message)
