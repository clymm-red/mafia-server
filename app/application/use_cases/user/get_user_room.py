from uuid import UUID

from domain.logging import get_logger
from application.dto import UserRoomDTO
from application.services import UserService


logger = get_logger(f"{__name__}.GetUserRoomUseCase")


class GetUserRoomUseCase:
    def __init__(self, user_service: UserService) -> None:
        self._user_service = user_service

    async def execute(self, user_id: UUID) -> UserRoomDTO | None:
        logger.debug("GetUserRoomUseCase.execute")
        return await self._user_service.get_user_joined_room(user_id)
