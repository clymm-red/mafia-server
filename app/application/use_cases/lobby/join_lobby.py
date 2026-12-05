from uuid import UUID

from domain.ports import EventBus
from domain.events import UserJoinedEvent
from application.dto import JoinLobbyResult
from application.mappers import to_lobby_dto
from domain.value_objects import UserRef, Username
from infrastructure.logger import get_logger
from infrastructure.redis.repositories import LobbyRepository


logger = get_logger(f"{__name__}.JoinLobbyUseCase")


class JoinLobbyUseCase:
    def __init__(
        self,
        lobby_repository: LobbyRepository,
        event_bus: EventBus,
    ):
        self._lobby_repository = lobby_repository
        self._event_bus = event_bus

    async def execute(
        self, lobby_id: str, user_id: UUID, username: str
    ) -> JoinLobbyResult:
        lobby, was_added = await self._lobby_repository.add_participant(
            lobby_id, user_id
        )
        logger.info(f"User {user_id} подключен к лобби {lobby_id}")

        if was_added:
            await self._event_bus.publish(
                UserJoinedEvent(
                    lobby_id=lobby_id,
                    user=UserRef(
                        id=user_id,
                        username=Username(username),
                    ),
                )
            )

        return JoinLobbyResult(
            lobby=to_lobby_dto(lobby),
            was_added=was_added,
        )
