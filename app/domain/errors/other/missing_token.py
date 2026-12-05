from domain.errors.abstract.authentication import AuthenticationError


class MissingTokenError(AuthenticationError):
    default_message = "Токен не предоставлен"
