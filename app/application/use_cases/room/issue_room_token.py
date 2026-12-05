from uuid import UUID

from domain.ports import RoomTokenRepository
from domain.errors import RoomAccessDeniedError
from domain.logging import get_logger
from application.dto import IssuedRoomTokenDTO
from application.services import JWTService, UserService


logger = get_logger(f"{__name__}.IssueRoomTokenUseCase")

ROOM_TOKEN_TTL_HOURS = 24
ROOM_TOKEN_TTL_SECONDS = ROOM_TOKEN_TTL_HOURS * 60 * 60


class IssueRoomTokenUseCase:
    """Выпускает новый room-токен и вытесняет предыдущий.

    Токен привязан к пользователю и комнате. Повторная выдача перезаписывает
    сохранённый ``jti``, поэтому старый токен сразу становится недействительным.
    """

    def __init__(
        self,
        jwt_service: JWTService,
        room_token_repository: RoomTokenRepository,
        user_service: UserService,
    ) -> None:
        self._jwt_service = jwt_service
        self._room_token_repository = room_token_repository
        self._user_service = user_service

    async def execute(self, room_id: str, user_id: UUID) -> IssuedRoomTokenDTO:
        logger.debug("IssueRoomTokenUseCase.execute")

        active_room = await self._user_service.get_user_joined_room(user_id)
        if active_room is None or active_room.room_id != room_id:
            raise RoomAccessDeniedError()

        issued = await self._jwt_service.create_room_token(
            user_id,
            room_id,
            ROOM_TOKEN_TTL_HOURS,
        )
        await self._room_token_repository.save(
            user_id,
            room_id,
            issued.jti,
            ttl_seconds=ROOM_TOKEN_TTL_SECONDS,
        )

        return issued
