from domain.errors.abstract.conflict import ConflictError


class RoomSessionReplacedError(ConflictError):
    """Room-токен вытеснен более новым токеном пользователя."""

    default_message = "Сессия комнаты заменена другим подключением"
