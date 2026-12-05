from uuid import UUID

from domain.ports import AvatarRepository
from domain.logging import get_logger


logger = get_logger(f"{__name__}.UploadUserAvatarUseCase")


class UploadUserAvatarUseCase:
    def __init__(self, avatar_repository: AvatarRepository) -> None:
        self._avatar_repository = avatar_repository

    async def execute(
        self,
        user_id: UUID,
        data: bytes,
        filename: str | None,
        content_type: str | None,
    ) -> bool:
        logger.debug("UploadUserAvatarUseCase.execute")
        return await self._avatar_repository.save_avatar(
            user_id, data, filename, content_type
        )
