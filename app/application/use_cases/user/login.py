from application.dto import TokenPairDTO
from domain.exceptions import InvalidCredentialsException
from application.services import SecurityService
from infrastructure.logger import get_logger
from infrastructure.database.repositories import UserRepository


logger = get_logger(f"{__name__}.LoginUseCase")


class LoginUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        security_service: SecurityService,
    ):
        self._user_repository = user_repository
        self._security_service = security_service

    async def execute(self, username: str, password: str) -> TokenPairDTO:
        """
        Аутентифицирует пользователя по логину и паролю.

        Raises:
            InvalidCredentialsException: неверный логин или пароль
        """
        logger.debug("LoginUseCase.execute")

        user = await self._user_repository.get_user_by_username(username)
        if user is None:
            self._security_service.dummy_verify(password)
            raise InvalidCredentialsException()

        if not self._security_service.verify_password(
            password, user.hashed_password
        ):
            raise InvalidCredentialsException()

        return await self._security_service.create_token_pair(
            str(user.username)
        )
