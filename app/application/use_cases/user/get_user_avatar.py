from uuid import UUID

from domain.ports import AvatarRepository
from domain.logging import get_logger
from domain.entities import AvatarContent


logger = get_logger(f"{__name__}.GetUserAvatarUseCase")


class GetUserAvatarUseCase:
    def __init__(self, avatar_repository: AvatarRepository) -> None:
        self._avatar_repository = avatar_repository

    async def execute(self, user_id: UUID) -> AvatarContent | None:
        logger.debug("GetUserAvatarUseCase.execute")
        return await self._avatar_repository.get_avatar(user_id)
