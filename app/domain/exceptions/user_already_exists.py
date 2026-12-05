from domain.exceptions.app import AppException


class UserAlreadyExistsException(AppException):
    def __init__(
        self,
        message: str | None = None,
        context_id: str | None = None,
    ):
        message = (
            message or "Пользователь с таким именем или email уже существует"
        )
        self.context_id = context_id
        super().__init__(message)
