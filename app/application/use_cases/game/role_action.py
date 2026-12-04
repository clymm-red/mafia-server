from uuid import UUID

from domain.enums import GameStage, GameAction
from domain.exceptions import DomainException, UnexpectedGameStageException
from infrastructure.logger import get_logger
from application.services.game_service import GameService
from application.services.game_manager_service import GameManagerService


logger = get_logger(f"{__name__}.RoleActionUseCase")


class RoleActionUseCase:
    def __init__(
        self,
        game_service: GameService,
        game_manager: GameManagerService,
    ):
        self._game_service = game_service
        self._game_manager = game_manager

    async def execute(
        self, game_id: str, actor_id: UUID, target_id: UUID
    ) -> None:
        """
        Обрабатывает ночной ход игрока.

        Raises:
            RoomNotFoundException: игра не найдена
            UnexpectedGameStageException: действие не в стадии ночи
            GameParticipantNotFoundException: актор или цель не в игре
        """
        logger.debug("RoleActionUseCase.execute")

        game = await self._game_service.get_game_by_id(game_id)

        if game.game_stage != GameStage.NIGHT:
            await self._game_manager.set_event(
                game_id, f"{GameAction.ROLE_ACTION}|"
            )
            raise UnexpectedGameStageException(
                context_id=game_id, stage=game.game_stage
            )

        try:
            result = await self._game_service.process_role_action(
                actor_id, game_id, target_id
            )
        except DomainException:
            await self._game_manager.set_event(
                game_id, f"{GameAction.ROLE_ACTION}|"
            )
            raise

        await self._game_manager.set_event(
            game_id,
            f"{GameAction.ROLE_ACTION}|"
            f"{result if isinstance(result, bool) else ''}",
        )
