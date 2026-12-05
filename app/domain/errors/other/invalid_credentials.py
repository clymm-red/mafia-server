from domain.errors.abstract.authentication import AuthenticationError


class InvalidCredentialsError(AuthenticationError):
    default_message = "Неверное имя пользователя или пароль"
