from domain.ports import LobbyRepository
from application.dto import LobbyDTO
from application.mappers import to_lobby_dto


class GetAllLobbiesUseCase:
    def __init__(self, lobby_repository: LobbyRepository) -> None:
        self._lobby_repository = lobby_repository

    async def execute(self) -> list[LobbyDTO]:
        lobbies = await self._lobby_repository.get_all()
        return [to_lobby_dto(lobby) for lobby in lobbies if lobby is not None]
