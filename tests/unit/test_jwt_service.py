import asyncio

import pytest

from domain.errors import InvalidTokenError
from application.config import JWTSettings
from application.services import JWTService


def test_jwt_service_uses_injected_settings() -> None:
    async def scenario() -> None:
        settings = JWTSettings(
            secret_key="unit-test-secret-value-0123456789abcdef",
            algorithm="HS256",
        )
        service = JWTService(settings)

        token = await service.create_access_token({"sub": "user-1"}, 5)
        payload = await service.decode_access_token(token)

        assert payload["sub"] == "user-1"

    asyncio.run(scenario())


def test_jwt_service_rejects_token_signed_with_other_secret() -> None:
    async def scenario() -> None:
        issuer = JWTService(
            JWTSettings(
                secret_key="issuer-secret-value-0123456789abcdef",
                algorithm="HS256",
            )
        )
        verifier = JWTService(
            JWTSettings(
                secret_key="verifier-secret-value-0123456789ab",
                algorithm="HS256",
            )
        )

        token = await issuer.create_access_token({"sub": "user-1"}, 5)

        with pytest.raises(InvalidTokenError):
            await verifier.decode_access_token(token)

    asyncio.run(scenario())
