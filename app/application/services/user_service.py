from uuid import UUID

from application.dto import UserRoomDTO
from domain.entities import User
from infrastructure.logger import get_logger
from infrastructure.redis.repositories import GameRepository, LobbyRepository
from infrastructure.database.repositories import UserRepository


logger = get_logger(f"{__name__}.UserService")


class UserService:
    def __init__(
        self,
        user_repository: UserRepository,
        lobby_repository: LobbyRepository,
        game_repository: GameRepository,
    ):
        self._user_repository = user_repository
        self._lobby_repository = lobby_repository
        self._game_repository = game_repository

    async def get_user_joined_room(self, user_id: UUID) -> UserRoomDTO | None:
        logger.debug("get_user_joined_room")
        room_id = await self._lobby_repository.get_user_active_room_id(user_id)

        if not room_id:
            return None

        lobby = await self._lobby_repository.get_lobby_by_id(room_id)

        return UserRoomDTO(room_id=room_id, is_lobby=bool(lobby))

    async def get_user_by_id(self, user_id: UUID) -> User | None:
        logger.debug("get_user_by_id")
        return await self._user_repository.get_user_by_id(user_id)
