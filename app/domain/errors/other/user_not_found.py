from domain.errors.abstract.not_found import ModelNotFoundError


class UserNotFoundError(ModelNotFoundError):
    default_message = "Пользователь не найден"

    def __init__(
        self,
        user_id: str | None = None,
        message: str | None = None,
    ) -> None:
        self.user_id = user_id
        if message is None and user_id is not None:
            message = f"Пользователь {user_id} не найден"
        super().__init__(message)
