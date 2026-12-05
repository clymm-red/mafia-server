from uuid import UUID

from domain.enums import GameStage, GameAction
from domain.errors import (
    PlayerDisabledError,
    UnexpectedGameStageError,
)
from domain.logging import get_logger
from application.services.game_service import GameService
from application.services.game_manager_service import GameManagerService


logger = get_logger(f"{__name__}.VoteUseCase")


class VoteUseCase:
    def __init__(
        self,
        game_service: GameService,
        game_manager: GameManagerService,
    ) -> None:
        self._game_service = game_service
        self._game_manager = game_manager

    async def execute(
        self, game_id: str, actor_id: UUID, target_id: UUID
    ) -> None:
        """
        Обрабатывает голос игрока.

        Raises:
            GameNotFoundError: игра не найдена
            UnexpectedGameStageError: действие не в стадии голосования
            GameParticipantNotFoundError: актор или цель не в игре
            PlayerDisabledError: игрок не может голосовать
        """
        logger.debug("VoteUseCase.execute")

        game = await self._game_service.get_game_by_id(game_id)

        if game.game_stage != GameStage.DAY_VOTE:
            raise UnexpectedGameStageError(
                game_id=game_id, stage=game.game_stage.value
            )

        try:
            await self._game_service.process_vote(actor_id, game_id, target_id)
        except PlayerDisabledError:
            await self._game_manager.set_event(game_id, f"{GameAction.VOTE}|")
            raise

        await self._game_manager.set_event(
            game_id, f"{GameAction.VOTE}|{target_id}"
        )
