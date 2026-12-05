from pwdlib import PasswordHash

from domain.logging import get_logger
from application.dto import TokenPairDTO
from application.services import JWTService


logger = get_logger(f"{__name__}.SecurityService")


class SecurityService:
    def __init__(self, jwt_service: JWTService) -> None:
        self._jwt_service = jwt_service
        self._pwd_context = PasswordHash.recommended()
        self._fake_hash = self._pwd_context.hash("nan1kanopasuwaad0")

    def verify_password(
        self, plain_password: str, hashed_password: str
    ) -> bool:
        """
        Проверяет, соответствует ли пароль хешу.
        """
        logger.debug("verify_password")
        return self._pwd_context.verify(plain_password, hashed_password)

    def dummy_verify(self, plain_password: str) -> None:
        """
        Выполняет проверку пароля для несуществующего пользователя, чтобы
        время ответа не зависело от наличия аккаунта.
        """
        logger.debug("dummy_verify")
        self._pwd_context.verify(plain_password, self._fake_hash)

    def get_password_hash(self, password: str) -> str:
        """
        Хеширует пароль.
        """
        logger.debug("get_password_hash")
        return self._pwd_context.hash(password)

    async def create_token_pair(self, username: str) -> TokenPairDTO:
        """
        Создаёт пару access и refresh токенов для пользователя.
        """
        logger.debug("create_token_pair")
        jwt_claims = {"sub": str(username)}

        access_token = await self._jwt_service.create_access_token(
            jwt_claims, 1200
        )
        refresh_token = await self._jwt_service.create_refresh_token(
            jwt_claims, 30
        )

        return TokenPairDTO(
            access_token=access_token,
            refresh_token=refresh_token,
        )
