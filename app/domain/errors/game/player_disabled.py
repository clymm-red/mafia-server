from domain.errors.abstract.permission_denied import PermissionDeniedError


class PlayerDisabledError(PermissionDeniedError):
    default_message = "Ваше действие заблокировано"
