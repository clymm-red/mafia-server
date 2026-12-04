from uuid import UUID

from domain.enums import GameStage, GameAction
from domain.exceptions import (
    UnexpectedGameStageException,
    GameParticipantNotFoundException,
)
from infrastructure.logger import get_logger
from application.services.game_service import GameService
from application.services.game_manager_service import GameManagerService


logger = get_logger(f"{__name__}.EndTalkUseCase")


class EndTalkUseCase:
    def __init__(
        self,
        game_service: GameService,
        game_manager: GameManagerService,
    ):
        self._game_service = game_service
        self._game_manager = game_manager

    async def execute(self, game_id: str, user_id: UUID) -> None:
        """
        Завершает речь игрока.

        Raises:
            RoomNotFoundException: игра не найдена
            GameParticipantNotFoundException: игрок не в игре
            UnexpectedGameStageException: действие не в стадии обсуждения
        """
        logger.debug("EndTalkUseCase.execute")

        game = await self._game_service.get_game_by_id(game_id)

        if not any(player.user.id == user_id for player in game.players):
            raise GameParticipantNotFoundException(
                context_id=game_id, user_id=str(user_id)
            )

        if game.game_stage not in (
            GameStage.DAY_TALK,
            GameStage.DAY_INTRO,
        ):
            raise UnexpectedGameStageException(
                context_id=game_id, stage=game.game_stage
            )

        await self._game_manager.set_event(game_id, GameAction.END_TALK)
