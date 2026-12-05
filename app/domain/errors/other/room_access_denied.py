from domain.errors.abstract.permission_denied import PermissionDeniedError


class RoomAccessDeniedError(PermissionDeniedError):
    """Пользователь не состоит в запрошенной комнате."""

    default_message = "Пользователь не состоит в этой комнате"
