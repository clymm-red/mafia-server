from uuid import UUID

from domain.ports import BotRepository, UserRepository
from domain.entities import User


class CompositeUserRepository(UserRepository):
    """Ищет людей в БД, а ботов — в Redis."""

    def __init__(
        self,
        user_repository: UserRepository,
        bot_repository: BotRepository,
    ) -> None:
        self._user_repository = user_repository
        self._bot_repository = bot_repository

    async def get_user_by_id(self, user_id: UUID) -> User | None:
        user = await self._user_repository.get_user_by_id(user_id)
        if user is not None:
            return user
        return await self._bot_repository.get_bot_by_id(user_id)

    async def get_user_by_username(self, username: str) -> User | None:
        return await self._user_repository.get_user_by_username(username)

    async def create_user(self, user: User) -> User:
        return await self._user_repository.create_user(user)
