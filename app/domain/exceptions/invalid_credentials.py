from domain.exceptions.app import AppException


class InvalidCredentialsException(AppException):
    def __init__(self, message: str | None = None):
        message = message or "Неверное имя пользователя или пароль"
        super().__init__(message)
