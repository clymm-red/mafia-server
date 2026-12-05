from uuid import UUID
from typing import Any

from domain.ports import RoomTokenRepository
from domain.errors import (
    InvalidTokenError,
    RoomAccessDeniedError,
    RoomSessionInvalidError,
    RoomSessionReplacedError,
)
from domain.logging import get_logger
from application.dto import RoomSessionDTO
from application.services import JWTService, UserService


logger = get_logger(f"{__name__}.AuthenticateRoomTokenUseCase")


class AuthenticateRoomTokenUseCase:
    """Проверяет room-токен и возвращает актуальную комнатную сессию.

    Проверки:
    1. подпись и срок действия JWT, ``type == "room"``;
    2. ``room_id`` из токена совпадает с ожидаемой комнатой;
    3. ``jti`` совпадает с сохранённым в Redis;
    4. пользователь существует;
    5. пользователь всё ещё состоит в этой комнате.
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

    async def execute(
        self, token: str, expected_room_id: str | None = None
    ) -> RoomSessionDTO:
        logger.debug("AuthenticateRoomTokenUseCase.execute")

        try:
            data = await self._jwt_service.decode_room_token(token)
        except InvalidTokenError as e:
            raise RoomSessionInvalidError() from e

        user_id = self._user_id_from(data)
        room_id = data.get("room_id")
        jti = data.get("jti")

        if not room_id or not jti:
            raise RoomSessionInvalidError()
        if expected_room_id is not None and room_id != expected_room_id:
            raise RoomSessionInvalidError()

        stored = await self._room_token_repository.get(user_id)
        if stored is None or stored.room_id != room_id:
            raise RoomSessionInvalidError()
        if stored.jti != jti:
            raise RoomSessionReplacedError()

        user = await self._user_service.get_user_by_id(user_id)
        if user is None:
            raise RoomSessionInvalidError()

        active_room = await self._user_service.get_user_joined_room(user_id)
        if active_room is None or active_room.room_id != room_id:
            raise RoomAccessDeniedError()

        return RoomSessionDTO(
            user_id=user_id,
            username=str(user.username),
            room_id=room_id,
            jti=jti,
        )

    @staticmethod
    def _user_id_from(data: dict[str, Any]) -> UUID:
        subject = data.get("sub")
        if not subject:
            raise RoomSessionInvalidError()
        try:
            return UUID(str(subject))
        except ValueError as e:
            raise RoomSessionInvalidError() from e
