from domain.errors import InvalidTokenError
from domain.logging import get_logger
from application.dto import TokenPairDTO
from application.services import JWTService, SecurityService


logger = get_logger(f"{__name__}.RefreshTokenUseCase")


class RefreshTokenUseCase:
    def __init__(
        self,
        jwt_service: JWTService,
        security_service: SecurityService,
    ) -> None:
        self._jwt_service = jwt_service
        self._security_service = security_service

    async def execute(self, refresh_token: str) -> TokenPairDTO:
        """
        Обновляет пару токенов по refresh-токену.

        Raises:
            InvalidTokenError: токен невалиден, истёк или имеет неверный тип
        """
        logger.debug("RefreshTokenUseCase.execute")

        data = await self._jwt_service.decode_refresh_token(refresh_token)
        username = data.get("sub")
        if not username:
            raise InvalidTokenError(
                message="В токене отсутствует пользователь",
            )

        return await self._security_service.create_token_pair(username)
