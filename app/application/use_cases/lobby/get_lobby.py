from application.dto import LobbyDTO
from domain.exceptions import RoomNotFoundException
from application.mappers import to_lobby_dto
from infrastructure.logger import get_logger
from infrastructure.redis.repositories import LobbyRepository


logger = get_logger(f"{__name__}.GetLobbyUseCase")


class GetLobbyUseCase:
    def __init__(self, lobby_repository: LobbyRepository):
        self._lobby_repository = lobby_repository

    async def execute(self, lobby_id: str) -> LobbyDTO:
        lobby = await self._lobby_repository.get_lobby_by_id(lobby_id)
        logger.debug("GetLobbyUseCase.execute")

        if lobby is None:
            raise RoomNotFoundException(context_id=lobby_id)

        return to_lobby_dto(lobby)
