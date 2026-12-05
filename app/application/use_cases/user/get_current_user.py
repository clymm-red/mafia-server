from application.dto import AuthenticatedUserDTO
from domain.exceptions import TokenException
from application.mappers import to_authenticated_user_dto
from application.services import JWTService
from infrastructure.logger import get_logger
from infrastructure.database.repositories import UserRepository


logger = get_logger(f"{__name__}.GetCurrentUserUseCase")


class GetCurrentUserUseCase:
    def __init__(
        self,
        jwt_service: JWTService,
        user_repository: UserRepository,
    ):
        self._jwt_service = jwt_service
        self._user_repository = user_repository

    async def execute(self, access_token: str) -> AuthenticatedUserDTO:
        """
        Восстанавливает пользователя по access-токену.

        Raises:
            TokenException: токен невалиден, истёк или пользователь не найден
        """
        logger.debug("GetCurrentUserUseCase.execute")

        data = await self._jwt_service.decode_access_token(access_token)
        username = data.get("sub")
        if not username:
            raise TokenException(
                expected_token="access",
                message="В токене отсутствует пользователь",
            )

        user = await self._user_repository.get_user_by_username(username)
        if user is None:
            raise TokenException(
                expected_token="access",
                message="Пользователь не найден",
            )

        return to_authenticated_user_dto(user)
