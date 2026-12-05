from uuid import uuid4

from application.dto import RegisterUserResult
from domain.entities import User
from application.mappers import to_authenticated_user_dto
from application.services import SecurityService
from domain.value_objects import Email, Username
from infrastructure.logger import get_logger
from infrastructure.database.repositories import UserRepository


logger = get_logger(f"{__name__}.RegisterUserUseCase")


class RegisterUserUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        security_service: SecurityService,
    ):
        self._user_repository = user_repository
        self._security_service = security_service

    async def execute(
        self, username: str, email: str, password: str
    ) -> RegisterUserResult:
        """
        Создаёт пользователя и выдаёт пару токенов.

        Raises:
            InvalidUsernameError, InvalidEmailError: некорректные данные
            UserAlreadyExistsError: username или email уже заняты
        """
        logger.debug("RegisterUserUseCase.execute")

        user = User(
            id=uuid4(),
            username=Username(username),
            email=Email(email),
            hashed_password=self._security_service.get_password_hash(password),
        )
        created_user = await self._user_repository.create_user(user)
        tokens = await self._security_service.create_token_pair(
            str(created_user.username)
        )

        return RegisterUserResult(
            user=to_authenticated_user_dto(created_user),
            tokens=tokens,
        )
