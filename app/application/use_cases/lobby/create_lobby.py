from uuid import UUID

from application.dto import LobbyDTO
from application.mappers import to_lobby_dto
from infrastructure.logger import get_logger
from infrastructure.redis.repositories import LobbyRepository


logger = get_logger(f"{__name__}.CreateLobbyUseCase")


class CreateLobbyUseCase:
    def __init__(self, lobby_repository: LobbyRepository):
        self._lobby_repository = lobby_repository

    async def execute(self, max_players: int, admin_id: UUID) -> LobbyDTO:
        lobby = await self._lobby_repository.create_lobby(admin_id, max_players)

        logger.info(f"User {lobby.admin.id} подключен к лобби {lobby.id}")

        return to_lobby_dto(lobby)
