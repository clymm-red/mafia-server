import uuid
from uuid import UUID
from typing import Any, Literal
from datetime import UTC, datetime, timedelta

import jwt

from domain.config import JWTSettings
from domain.errors import InvalidTokenError
from domain.logging import get_logger
from application.dto import IssuedRoomTokenDTO


logger = get_logger(f"{__name__}.JWTService", 10)


class JWTService:
    def __init__(self, settings: JWTSettings) -> None:
        self._secret_key = settings.secret_key
        self._algorithm = settings.algorithm

    async def create_access_token(
        self, jwt_claims: dict[str, Any], expires_in_minutes: int
    ) -> str:
        logger.debug("create_access_token")
        payload = jwt_claims.copy()
        expire = datetime.now(UTC) + timedelta(minutes=expires_in_minutes)

        payload.update(
            {
                "exp": expire.timestamp(),
                "type": "access",
                "jti": str(uuid.uuid4()),
                "iat": datetime.now(UTC).timestamp(),
            }
        )
        jwt_token = jwt.encode(
            payload, self._secret_key, algorithm=self._algorithm
        )
        return jwt_token

    async def create_refresh_token(
        self, jwt_claims: dict[str, Any], expires_in_days: int
    ) -> str:
        logger.debug("create_refresh_token")
        payload = jwt_claims.copy()
        expire = datetime.now(UTC) + timedelta(days=expires_in_days)

        payload.update(
            {
                "exp": expire,
                "type": "refresh",
                "jti": str(uuid.uuid4()),
                "iat": datetime.now(UTC),
            }
        )

        return jwt.encode(payload, self._secret_key, algorithm=self._algorithm)

    async def create_room_token(
        self,
        user_id: UUID,
        room_id: str,
        expires_in_hours: int,
    ) -> IssuedRoomTokenDTO:
        """Создаёт room-токен, привязанный к пользователю и комнате."""
        logger.debug("create_room_token")
        now = datetime.now(UTC)
        expire = now + timedelta(hours=expires_in_hours)
        jti = str(uuid.uuid4())

        payload = {
            "sub": str(user_id),
            "room_id": room_id,
            "exp": expire.timestamp(),
            "type": "room",
            "jti": jti,
            "iat": now.timestamp(),
        }
        token = jwt.encode(payload, self._secret_key, algorithm=self._algorithm)

        return IssuedRoomTokenDTO(
            token=token,
            jti=jti,
            expires_at=expire,
        )

    async def decode_access_token(self, token: str) -> dict[str, Any]:
        return await self._decode_token(token, expected_token="access")

    async def decode_refresh_token(self, token: str) -> dict[str, Any]:
        return await self._decode_token(token, expected_token="refresh")

    async def decode_room_token(self, token: str) -> dict[str, Any]:
        return await self._decode_token(token, expected_token="room")

    async def _decode_token(
        self,
        token: str,
        expected_token: Literal["access", "refresh", "room"],
    ) -> dict[str, Any]:
        logger.debug("_decode_token")
        try:
            data = jwt.decode(
                token, self._secret_key, algorithms=[self._algorithm]
            )
        except jwt.ExpiredSignatureError as e:
            logger.error(e)
            raise InvalidTokenError(message="Токен истёк") from e
        except jwt.InvalidTokenError as e:
            logger.error(e)
            raise InvalidTokenError(message="Невалидный токен") from e

        if data.get("type") != expected_token:
            raise InvalidTokenError(
                expected_token=expected_token,
                message="Неверный тип токена",
            )

        return data
