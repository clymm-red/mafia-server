from domain.errors.abstract.not_found import ModelNotFoundError


class AvatarNotFoundError(ModelNotFoundError):
    default_message = "Аватарка не найдена"

    def __init__(
        self,
        user_id: str | None = None,
        message: str | None = None,
    ) -> None:
        self.user_id = user_id
        if message is None and user_id is not None:
            message = f"Аватарка пользователя {user_id} не найдена"
        super().__init__(message)
