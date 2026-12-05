import asyncio
from uuid import UUID, uuid4
from unittest.mock import AsyncMock

import pytest

from domain.ports import RoomTokenState, UserRepository, RoomTokenRepository
from domain.errors import (
    InvalidTokenError,
    RoomSessionInvalidError,
)
from application.dto import UserRoomDTO
from domain.entities import User
from application.services import JWTService, UserService, SecurityService
from domain.value_objects import Email, Username
from application.use_cases import (
    RefreshTokenUseCase,
    GetCurrentUserUseCase,
    AuthenticateRoomTokenUseCase,
)


def _user(user_id: UUID) -> User:
    return User(
        id=user_id,
        username=Username("Alice"),
        email=Email("alice@mafia.local"),
        hashed_password="hash",
    )


def test_get_current_user_rejects_token_without_subject() -> None:
    async def scenario() -> None:
        jwt_service = AsyncMock(spec=JWTService)
        jwt_service.decode_access_token.return_value = {}
        user_repository = AsyncMock(spec=UserRepository)
        use_case = GetCurrentUserUseCase(jwt_service, user_repository)

        with pytest.raises(InvalidTokenError):
            await use_case.execute("token")

        user_repository.get_user_by_username.assert_not_awaited()

    asyncio.run(scenario())


def test_get_current_user_rejects_unknown_user() -> None:
    async def scenario() -> None:
        jwt_service = AsyncMock(spec=JWTService)
        jwt_service.decode_access_token.return_value = {"sub": "ghost"}
        user_repository = AsyncMock(spec=UserRepository)
        user_repository.get_user_by_username.return_value = None
        use_case = GetCurrentUserUseCase(jwt_service, user_repository)

        with pytest.raises(InvalidTokenError):
            await use_case.execute("token")

    asyncio.run(scenario())


def test_refresh_rejects_token_without_subject() -> None:
    async def scenario() -> None:
        jwt_service = AsyncMock(spec=JWTService)
        jwt_service.decode_refresh_token.return_value = {}
        security_service = AsyncMock(spec=SecurityService)
        use_case = RefreshTokenUseCase(jwt_service, security_service)

        with pytest.raises(InvalidTokenError):
            await use_case.execute("token")

        security_service.create_token_pair.assert_not_awaited()

    asyncio.run(scenario())


def test_authenticate_room_token_returns_session() -> None:
    async def scenario() -> None:
        user_id = uuid4()
        data = {"sub": str(user_id), "room_id": "room-1", "jti": "jti-1"}
        jwt_service = AsyncMock(spec=JWTService)
        jwt_service.decode_room_token.return_value = data
        room_tokens = AsyncMock(spec=RoomTokenRepository)
        room_tokens.get.return_value = RoomTokenState(
            room_id="room-1", jti="jti-1"
        )
        user_service = AsyncMock(spec=UserService)
        user_service.get_user_by_id.return_value = _user(user_id)
        user_service.get_user_joined_room.return_value = UserRoomDTO(
            room_id="room-1", is_lobby=True
        )
        use_case = AuthenticateRoomTokenUseCase(
            jwt_service, room_tokens, user_service
        )

        session = await use_case.execute("token", expected_room_id="room-1")

        assert session.user_id == user_id
        assert session.username == "Alice"
        assert session.room_id == "room-1"
        assert session.jti == "jti-1"

    asyncio.run(scenario())


@pytest.mark.parametrize("missing", ["room_id", "jti"])
def test_authenticate_room_token_rejects_incomplete_token(missing: str) -> None:
    async def scenario() -> None:
        data = {
            "sub": str(uuid4()),
            "room_id": "room-1",
            "jti": "jti-1",
        }
        del data[missing]
        jwt_service = AsyncMock(spec=JWTService)
        jwt_service.decode_room_token.return_value = data
        room_tokens = AsyncMock(spec=RoomTokenRepository)
        user_service = AsyncMock(spec=UserService)
        use_case = AuthenticateRoomTokenUseCase(
            jwt_service, room_tokens, user_service
        )

        with pytest.raises(RoomSessionInvalidError):
            await use_case.execute("token")

        room_tokens.get.assert_not_awaited()

    asyncio.run(scenario())


def test_authenticate_room_token_rejects_token_without_subject() -> None:
    async def scenario() -> None:
        jwt_service = AsyncMock(spec=JWTService)
        jwt_service.decode_room_token.return_value = {
            "room_id": "room-1",
            "jti": "jti-1",
        }
        room_tokens = AsyncMock(spec=RoomTokenRepository)
        user_service = AsyncMock(spec=UserService)
        use_case = AuthenticateRoomTokenUseCase(
            jwt_service, room_tokens, user_service
        )

        with pytest.raises(RoomSessionInvalidError):
            await use_case.execute("token")

        room_tokens.get.assert_not_awaited()

    asyncio.run(scenario())


def test_authenticate_room_token_rejects_malformed_subject() -> None:
    async def scenario() -> None:
        jwt_service = AsyncMock(spec=JWTService)
        jwt_service.decode_room_token.return_value = {
            "sub": "not-a-uuid",
            "room_id": "room-1",
            "jti": "jti-1",
        }
        room_tokens = AsyncMock(spec=RoomTokenRepository)
        user_service = AsyncMock(spec=UserService)
        use_case = AuthenticateRoomTokenUseCase(
            jwt_service, room_tokens, user_service
        )

        with pytest.raises(RoomSessionInvalidError):
            await use_case.execute("token")

        room_tokens.get.assert_not_awaited()

    asyncio.run(scenario())


def test_authenticate_room_token_rejects_unknown_user() -> None:
    async def scenario() -> None:
        user_id = uuid4()
        jwt_service = AsyncMock(spec=JWTService)
        jwt_service.decode_room_token.return_value = {
            "sub": str(user_id),
            "room_id": "room-1",
            "jti": "jti-1",
        }
        room_tokens = AsyncMock(spec=RoomTokenRepository)
        room_tokens.get.return_value = RoomTokenState(
            room_id="room-1", jti="jti-1"
        )
        user_service = AsyncMock(spec=UserService)
        user_service.get_user_by_id.return_value = None
        use_case = AuthenticateRoomTokenUseCase(
            jwt_service, room_tokens, user_service
        )

        with pytest.raises(RoomSessionInvalidError):
            await use_case.execute("token")

        user_service.get_user_joined_room.assert_not_awaited()

    asyncio.run(scenario())
