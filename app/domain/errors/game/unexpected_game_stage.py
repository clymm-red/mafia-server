from domain.errors.abstract.conflict import ConflictError


class UnexpectedGameStageError(ConflictError):
    default_message = "Действие недоступно на текущей стадии"

    def __init__(
        self,
        game_id: str | None = None,
        stage: str | None = None,
        message: str | None = None,
    ) -> None:
        self.game_id = game_id
        self.stage = stage
        if message is None and game_id is not None and stage is not None:
            message = f"Действие недоступно в стадии {stage} игры {game_id}"
        super().__init__(message)
