from domain.errors.abstract.permission_denied import PermissionDeniedError


class RoomSessionInvalidError(PermissionDeniedError):
    """Room-токен отсутствует, истёк или не соответствует комнате."""

    default_message = "Сессия комнаты недействительна"
