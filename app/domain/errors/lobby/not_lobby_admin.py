from domain.errors.abstract.permission_denied import PermissionDeniedError


class NotLobbyAdminError(PermissionDeniedError):
    default_message = "Только создатель лобби может выполнить это действие"

    def __init__(
        self,
        lobby_id: str | None = None,
        user_id: str | None = None,
        message: str | None = None,
    ) -> None:
        self.lobby_id = lobby_id
        self.user_id = user_id
        super().__init__(message)
