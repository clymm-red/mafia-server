from uuid import UUID

from domain.ports import EventBus, LobbyRepository
from domain.events import UserLeftEvent, LobbyDeletedEvent
from domain.logging import get_logger
from application.dto import LeaveLobbyResult
from domain.value_objects import UserRef, Username


logger = get_logger(f"{__name__}.LeaveLobbyUseCase")


class LeaveLobbyUseCase:
    def __init__(
        self,
        lobby_repository: LobbyRepository,
        event_bus: EventBus,
    ) -> None:
        self._lobby_repository = lobby_repository
        self._event_bus = event_bus

    async def execute(
        self, lobby_id: str, user_id: UUID, username: str
    ) -> LeaveLobbyResult:
        """
        Удаляет пользователя из лобби.

        Returns:
            LeaveLobbyResult: `lobby_deleted` равен True, если вместе с
                админом было удалено всё лобби
        """
        logger.debug("LeaveLobbyUseCase.execute")

        lobby_deleted = await self._lobby_repository.remove_participant(
            lobby_id, user_id
        )

        if lobby_deleted:
            await self._event_bus.publish(LobbyDeletedEvent(lobby_id=lobby_id))
        else:
            await self._event_bus.publish(
                UserLeftEvent(
                    lobby_id=lobby_id,
                    user=UserRef(
                        id=user_id,
                        username=Username(username),
                    ),
                )
            )

        return LeaveLobbyResult(lobby_deleted=lobby_deleted)
