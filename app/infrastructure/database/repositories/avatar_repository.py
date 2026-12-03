from uuid import UUID
from datetime import datetime

from fastapi import UploadFile
from sqlalchemy import delete, select
from botocore.exceptions import ClientError

from application.dto import AvatarFile
from infrastructure.logger import get_logger
from infrastructure.factories import DBSessionFactory
from infrastructure.database.models.avatar_model import AvatarModel
from infrastructure.s3.repositories.s3repository import S3Repository


logger = get_logger(f"{__name__}.AvatarRepository")


class AvatarRepository:
    def __init__(
        self,
        session_factory: DBSessionFactory,
        s3_repository: S3Repository,
        bucket_name: str = "avatars",
    ):
        self.session_factory = session_factory
        self.s3_repository = s3_repository
        self.bucket_name = bucket_name

    async def get_avatar_file(self, user_id: UUID) -> AvatarFile | None:
        """
        Получает файл аватарки из RustFS вместе с метаданными
        """
        logger.debug(f"get_avatar_file for user: {user_id}")

        # Получаем метаданные из БД
        metadata = await self._get_avatar_metadata(user_id)
        if metadata is None:
            return None

        file_key, content_type, updated_at = metadata

        try:
            # Получаем файл из RustFS
            file = await self.s3_repository.get_file(file_key)
        except ClientError as e:
            logger.error(f"Failed to get avatar from S3: {e}")
            return None

        return AvatarFile(
            data=file,
            content_type=content_type or "image/jpeg",
            updated_at=updated_at,
        )

    async def upload_avatar(self, user_id: UUID, file: UploadFile) -> bool:
        """
        Загружает аватарку в RustFS
        """
        logger.info(f"upload_avatar {user_id}")
        logger.info(f"file:\n{file.content_type}\n{file.filename}")
        # Генерируем путь
        file_extension = (
            file.filename.split(".")[-1] if file.filename else "jpg"
        )
        file_key = f"avatars/{user_id}/avatar.{file_extension}"

        # Читаем файл
        content = await file.read()
        logger.info(f"\n\tfile_key:{file_key}\n\tcontent:{content[:80]}")

        # Запоминаем старый ключ до перезаписи метаданных
        old_file_key = await self._get_file_key_by_user_id(user_id)

        try:
            # Загружаем в RustFS
            await self.s3_repository.upload(file_key, content)
            # Сохраняем метаданные в БД

            await self._save_avatar_metadata(
                user_id, file_key, file, len(content)
            )
            # Если была старая аватарка - удаляем

            if old_file_key and old_file_key != file_key:
                await self._delete_file(old_file_key)

            return True

        except ClientError as e:
            logger.exception(e)
            return False

    async def delete_avatar(self, user_id: UUID) -> bool:
        """
        Удаляет аватарку пользователя
        Returns: True если удалено, False если не было
        """
        logger.debug(f"delete_avatar for user: {user_id}")

        # Получаем путь к файлу
        file_key = await self._get_file_key_by_user_id(user_id)
        if not file_key:
            return False

        try:
            # Удаляем файл из RustFS
            await self.s3_repository.delete(file_key)

            # Удаляем запись из БД
            await self._delete_avatar_metadata(user_id)

            return True

        except ClientError as e:
            logger.error(f"S3 delete error: {e}")
            return False

    async def _get_file_key_by_user_id(self, user_id: UUID) -> str | None:
        """Получает file_key из БД по user_id"""
        session = await self.session_factory.get_session()
        async with session:
            statement = select(AvatarModel.file_key).where(
                AvatarModel.user_id == user_id
            )
            result = await session.execute(statement)
            return result.scalar_one_or_none()

    async def _get_avatar_metadata(
        self, user_id: UUID
    ) -> tuple[str, str, datetime | None] | None:
        """Получает file_key, content_type и updated_at из БД"""
        session = await self.session_factory.get_session()
        async with session:
            statement = select(
                AvatarModel.file_key,
                AvatarModel.content_type,
                AvatarModel.updated_at,
            ).where(AvatarModel.user_id == user_id)
            result = await session.execute(statement)
            row = result.one_or_none()
            if row is None:
                return None
            return row.file_key, row.content_type, row.updated_at

    async def _save_avatar_metadata(
        self, user_id: UUID, file_key: str, file: UploadFile, file_size: int
    ):
        """Сохраняет метаданные в БД"""
        session = await self.session_factory.get_session()
        async with session:
            async with session.begin():
                # Проверяем, есть ли уже запись
                stmt = select(AvatarModel).where(AvatarModel.user_id == user_id)
                result = await session.execute(stmt)
                avatar_model = result.scalar_one_or_none()

                if avatar_model:
                    # Обновляем существующую
                    avatar_model.file_key = file_key
                    avatar_model.file_name = file.filename or "avatar"
                    avatar_model.file_size = file_size
                    avatar_model.content_type = (
                        file.content_type or "image/jpeg"
                    )
                else:
                    # Создаём новую
                    avatar_model = AvatarModel(
                        user_id=user_id,
                        file_key=file_key,
                        file_name=file.filename or "avatar",
                        file_size=file_size,
                        content_type=file.content_type or "image/jpeg",
                        updated_at=datetime.now(),
                    )
                    session.add(avatar_model)

    async def _delete_avatar_metadata(self, user_id: UUID):
        """Удаляет метаданные из БД"""
        session = await self.session_factory.get_session()
        async with session:
            async with session.begin():
                stmt = delete(AvatarModel).where(AvatarModel.user_id == user_id)
                await session.execute(stmt)

    async def _delete_file(self, file_key: str) -> None:
        """Удаляет файл из S3"""
        try:
            await self.s3_repository.delete(file_key)
        except ClientError as e:
            logger.warning(f"Failed to delete old avatar: {e}")
