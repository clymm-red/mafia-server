from uuid import UUID

from fastapi import UploadFile

from infrastructure.logger import get_logger
from infrastructure.database.repositories import AvatarRepository


logger = get_logger(f"{__name__}.UploadUserAvatarUseCase")


class UploadUserAvatarUseCase:
    def __init__(self, avatar_repository: AvatarRepository):
        self._avatar_repository = avatar_repository

    async def execute(self, user_id: UUID, file: UploadFile) -> bool:
        logger.debug("UploadUserAvatarUseCase.execute")
        return await self._avatar_repository.save_avatar(user_id, file)
