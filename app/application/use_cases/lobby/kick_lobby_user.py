from uuid import UUID

from domain.ports import EventBus
from domain.events import UserKickedEvent
from domain.exceptions import (
    RoomNotFoundException,
    NotLobbyAdminException,
    CannotKickLobbyAdminException,
    LobbyParticipantNotFoundException,
)
from infrastructure.logger import get_logger
from infrastructure.redis.repositories import LobbyRepository


logger = get_logger(f"{__name__}.KickLobbyUserUseCase")


class KickLobbyUserUseCase:
    def __init__(
        self,
        lobby_repository: LobbyRepository,
        event_bus: EventBus,
    ):
        self._lobby_repository = lobby_repository
        self._event_bus = event_bus

    async def execute(
        self, lobby_id: str, admin_id: UUID, target_id: UUID
    ) -> None:
        """
        Удаляет участника из лобби по решению админа.

        Raises:
            RoomNotFoundException: лобби не найдено
            NotLobbyAdminException: кикает не админ
            CannotKickLobbyAdminException: target — сам админ
            LobbyParticipantNotFoundException: target не в лобби
        """
        logger.debug("KickLobbyUserUseCase.execute")

        lobby = await self._lobby_repository.get_lobby_by_id(lobby_id)
        if lobby is None:
            raise RoomNotFoundException(context_id=lobby_id)

        if lobby.admin.id != admin_id:
            raise NotLobbyAdminException(
                "Только создатель лобби может кикать",
                context_id=lobby_id,
                user_id=str(admin_id),
            )

        if target_id == lobby.admin.id:
            raise CannotKickLobbyAdminException(context_id=lobby_id)

        if not any(
            participant.id == target_id for participant in lobby.participants
        ):
            raise LobbyParticipantNotFoundException(
                context_id=lobby_id, user_id=str(target_id)
            )

        await self._lobby_repository.remove_participant(lobby_id, target_id)
        await self._event_bus.publish(
            UserKickedEvent(lobby_id=lobby_id, user_id=target_id)
        )
