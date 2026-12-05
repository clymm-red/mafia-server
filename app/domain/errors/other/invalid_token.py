from domain.errors.abstract.authentication import AuthenticationError


class InvalidTokenError(AuthenticationError):
    default_message = "Невалидный токен"

    def __init__(
        self,
        message: str | None = None,
        expected_token: str | None = None,
    ) -> None:
        self.expected_token = expected_token
        super().__init__(message)
