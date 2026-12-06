from uuid import UUID, uuid4

from domain.ports import EventBus, BotRepository, LobbyRepository
from domain.errors import (
    LobbyFullError,
    LobbyNotFoundError,
    NotLobbyAdminError,
)
from domain.events import UserJoinedEvent
from domain.logging import get_logger
from application.dto import LobbyDTO
from domain.entities import User
from application.mappers import to_lobby_dto
from domain.value_objects import Email, UserRef, Username


logger = get_logger(f"{__name__}.AddBotsToLobbyUseCase")


class AddBotsToLobbyUseCase:
    def __init__(
        self,
        lobby_repository: LobbyRepository,
        bot_repository: BotRepository,
        event_bus: EventBus,
    ) -> None:
        self._lobby_repository = lobby_repository
        self._bot_repository = bot_repository
        self._event_bus = event_bus

    async def execute(
        self, lobby_id: str, admin_id: UUID, count: int
    ) -> LobbyDTO:
        """
        Добавляет ботов в лобби.

        Raises:
            LobbyNotFoundError: лобби не найдено
            NotLobbyAdminError: добавляет не админ
            LobbyFullError: в лобби не хватает мест
        """
        logger.debug("AddBotsToLobbyUseCase.execute")

        lobby = await self._lobby_repository.get_lobby_by_id(lobby_id)
        if lobby is None:
            raise LobbyNotFoundError(lobby_id=lobby_id)

        if lobby.admin.id != admin_id:
            raise NotLobbyAdminError(
                lobby_id=lobby_id,
                user_id=str(admin_id),
                message="Только создатель лобби может добавлять ботов",
            )

        if len(lobby.participants) + count > lobby.max_players:
            raise LobbyFullError(lobby_id=lobby_id)

        existing_names = {
            str(participant.username) for participant in lobby.participants
        }
        next_index = 1

        for _ in range(count):
            username, next_index = self._next_username(
                existing_names, next_index
            )
            existing_names.add(username)

            bot = User(
                id=uuid4(),
                username=Username(username),
                email=Email(f"bot-{uuid4().hex}@bots.mafia.invalid"),
                hashed_password="",
                is_bot=True,
            )
            await self._bot_repository.save_bot(bot)
            await self._lobby_repository.add_participant(lobby_id, bot.id)
            await self._event_bus.publish(
                UserJoinedEvent(
                    lobby_id=lobby_id,
                    user=UserRef(id=bot.id, username=bot.username),
                )
            )
            logger.info(f"В лобби {lobby_id} добавлен бот {bot.username}")

        updated_lobby = await self._lobby_repository.get_lobby_by_id(lobby_id)
        if updated_lobby is None:
            raise LobbyNotFoundError(lobby_id=lobby_id)
        return to_lobby_dto(updated_lobby)

    @staticmethod
    def _next_username(
        existing_names: set[str], start_index: int
    ) -> tuple[str, int]:
        index = start_index
        while True:
            username = f"Бот-{index}"
            index += 1
            if username not in existing_names:
                return username, index
