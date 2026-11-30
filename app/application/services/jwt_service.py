import uuid
from typing import Any
from datetime import UTC, datetime, timedelta

import jwt

from domain.exceptions import AppException
from infrastructure.logger import get_logger
from infrastructure.environment import env


logger = get_logger(f"{__name__}.JWTService", 10)


class JWTService:
    def __init__(self):
        self._secret_key = env.jwt.secret_key
        self._algorithm = env.jwt.algorithm

    async def create_access_token(
        self, jwt_claims: dict[str, Any], expires_in_minutes: int
    ):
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
    ):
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

    async def decode_token(self, token: str):
        logger.debug("decode_token")
        try:
            return jwt.decode(
                token, self._secret_key, algorithms=[self._algorithm]
            )
        except jwt.ExpiredSignatureError as e:
            logger.error(e)
            raise AppException(message="Expired token")
        except jwt.InvalidTokenError as e:
            logger.error(e)
            raise AppException(message="Invalid token")
        except Exception as e:
            logger.error(e.args)
            raise AppException(*(e.args))
