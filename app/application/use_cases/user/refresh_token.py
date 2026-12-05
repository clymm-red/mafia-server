from application.dto import TokenPairDTO
from domain.exceptions import TokenException
from application.services import JWTService, SecurityService
from infrastructure.logger import get_logger


logger = get_logger(f"{__name__}.RefreshTokenUseCase")


class RefreshTokenUseCase:
    def __init__(
        self,
        jwt_service: JWTService,
        security_service: SecurityService,
    ):
        self._jwt_service = jwt_service
        self._security_service = security_service

    async def execute(self, refresh_token: str) -> TokenPairDTO:
        """
        Обновляет пару токенов по refresh-токену.

        Raises:
            TokenException: токен невалиден, истёк или имеет неверный тип
        """
        logger.debug("RefreshTokenUseCase.execute")

        data = await self._jwt_service.decode_refresh_token(refresh_token)
        username = data.get("sub")
        if not username:
            raise TokenException(
                expected_token="refresh",
                message="В токене отсутствует пользователь",
            )

        return await self._security_service.create_token_pair(username)
