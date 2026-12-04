from domain.enums import Topic, GameStage
from domain.exceptions.domain import DomainException


class UnexpectedGameStageException(DomainException):
    def __init__(
        self,
        message: str | None = None,
        context_id: str | None = None,
        stage: GameStage | None = None,
    ):
        message = message or (
            f"Действие недоступно в стадии {stage} игры {context_id}"
        )
        self.context_id = context_id
        self.stage = stage
        super().__init__(Topic.GAME, message)
