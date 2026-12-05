from domain.ports import LobbyRepository
from domain.errors import LobbyNotFoundError
from domain.logging import get_logger
from application.dto import LobbyDTO
from application.mappers import to_lobby_dto


logger = get_logger(f"{__name__}.GetLobbyUseCase")


class GetLobbyUseCase:
    def __init__(self, lobby_repository: LobbyRepository) -> None:
        self._lobby_repository = lobby_repository

    async def execute(self, lobby_id: str) -> LobbyDTO:
        lobby = await self._lobby_repository.get_lobby_by_id(lobby_id)
        logger.debug("GetLobbyUseCase.execute")

        if lobby is None:
            raise LobbyNotFoundError(lobby_id=lobby_id)

        return to_lobby_dto(lobby)
