from uuid import UUID

from domain.ports import EventBus
from domain.errors import (
    LobbyNotFoundError,
    NotLobbyAdminError,
    CannotKickLobbyAdminError,
    LobbyParticipantNotFoundError,
)
from domain.events import UserKickedEvent
from domain.value_objects import UserRef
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
            LobbyNotFoundError: лобби не найдено
            NotLobbyAdminError: кикает не админ
            CannotKickLobbyAdminError: target — сам админ
            LobbyParticipantNotFoundError: target не в лобби
        """
        logger.debug("KickLobbyUserUseCase.execute")

        lobby = await self._lobby_repository.get_lobby_by_id(lobby_id)
        if lobby is None:
            raise LobbyNotFoundError(lobby_id=lobby_id)

        if lobby.admin.id != admin_id:
            raise NotLobbyAdminError(
                lobby_id=lobby_id,
                user_id=str(admin_id),
                message="Только создатель лобби может кикать",
            )

        if target_id == lobby.admin.id:
            raise CannotKickLobbyAdminError(lobby_id=lobby_id)

        target = next(
            (
                participant
                for participant in lobby.participants
                if participant.id == target_id
            ),
            None,
        )
        if target is None:
            raise LobbyParticipantNotFoundError(
                lobby_id=lobby_id, user_id=str(target_id)
            )

        await self._lobby_repository.remove_participant(lobby_id, target_id)
        await self._event_bus.publish(
            UserKickedEvent(
                lobby_id=lobby_id,
                user=UserRef(id=target.id, username=target.username),
            )
        )
