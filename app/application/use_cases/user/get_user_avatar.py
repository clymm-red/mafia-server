from uuid import UUID

from application.dto import AvatarFile
from infrastructure.logger import get_logger
from infrastructure.database.repositories import AvatarRepository


logger = get_logger(f"{__name__}.GetUserAvatarUseCase")


class GetUserAvatarUseCase:
    def __init__(self, avatar_repository: AvatarRepository):
        self._avatar_repository = avatar_repository

    async def execute(self, user_id: UUID) -> AvatarFile | None:
        logger.debug("GetUserAvatarUseCase.execute")
        return await self._avatar_repository.get_avatar(user_id)
